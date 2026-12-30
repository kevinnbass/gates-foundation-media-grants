#!/usr/bin/env python3
"""python3 -I build/draw.py : draws out/2_PICTURE_1.png, out/look_390.png, out/look_1000.png and ELEMENTS.tsv from tables/ (count.py makes them from the foundation's download).
One time line, 2005 to 2026. Bars up: grants whose purpose says "progressive" of people or ideas. Bars down: grants that say "conservative". One scale of dollars for both."""
import csv,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent.parent;OUT=D/'out'
FONTS=Path('fonts')
PAPER,INK,INK2,MUTED,LINE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
COL={'progressive':'#275a82','conservative':'#b04130'}           # the two sides of LOOK.md, one meaning each
W,M=3000,135;AX0,AX1=2005,2027;PXM=620                           # PXM: pixels of bar per $1,000,000
LIST='https://www.gatesfoundation.org/about/committed-grants/download';LISTF='papers/gates_committed_grants_updated_2026-12-15.csv'
def font(n,s,*a):f=ImageFont.truetype(str(FONTS/n),s);f.set_variation_by_axes(list(a));return f
inter=lambda s,w=400:font('inter.woff2',s,32,w)
serif=lambda s,w=650:font('newsreader.woff2',s,w,72)
T=lambda n:list(csv.DictReader(open(D/'tables'/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
G=T('the_seven.tsv');S={r['what']:r for r in T('sums.tsv')};O=T('other_progressive.tsv')
MON=['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.']
# what is shown of each purpose: (first words, last words) of the paper, and the words in the color of the side
CUT={'OPP39505':('builds capacity','union locals','progressive teacher union locals'),'OPP1015056':('education reforms','implement them','progressive states'),'OPP1105906':('developing and','postsecondary access','progressive policy ideas'),
 'INV-050718':('engage','international development','Canadian Conservatives'),'INV-059684':('to build','conservative policymakers','among conservative policymakers'),'INV-071811':('engage','international development','Canadian Conservatives'),'INV-080836':('To build','through education.','among conservative policymakers through education.')}
E=[];BOX=[]
def el(shown,exact,addr,file,place):E.append((shown,exact,addr,file,place))
def src(g):return g['address'],f"papers/{g['grant_id'].lower()}.html"
im=Image.new('RGB',(W,5000),PAPER);d=ImageDraw.Draw(im)
def text(x,y,s,f,fill=INK,anchor='ls'):
    d.text((x,y),s,font=f,fill=fill,anchor=anchor);b=d.textbbox((x,y),s,font=f,anchor=anchor);BOX.append((s,b));return b[2]
def runs(x,y,parts,width,lh):
    """words of several fonts and colors, broken into lines; parts: [(text,font,color)]; a no-break space keeps words together"""
    cur=x
    for s,f,c in parts:
        for w in re.findall(r'[^ ]+ ?| ',s):
            l=f.getlength(w.rstrip(' '))
            if cur+l>x+width and cur>x:cur=x;y+=lh
            if w!=' ':d.text((cur,y),w,font=f,fill=c,anchor='ls');BOX.append((w,d.textbbox((cur,y),w.rstrip(' '),font=f,anchor='ls')))
            cur+=f.getlength(w)
    return y
def X(m):a,b=map(int,m.split('-'));return M+(a+(b-.5)/12-AX0)*(W-2*M)/(AX1-AX0)
usd=lambda n:f'${int(n):,}'
P=[g for g in G if g['side']=='progressive'];C=[g for g in G if g['side']=='conservative']
# ---- head
y=172;big=serif(142,680)
y=runs(M,y,[('Gates grants back ',big,INK),('“progressive”',big,COL['progressive']),(' ideas and pitch foreign aid to ',big,INK),('“conservatives”',big,COL['conservative'])],W-2*M,152)
el('Gates grants back “progressive” ideas and pitch foreign aid to “conservatives”','our title for the seven purposes below; "back" and "pitch" are our words, the quotation marks hold the words of the list',LIST,'tables/the_seven.tsv','all rows')
n=int(S['whole list']['grants']);y+=112
sub=f'Every grant whose stated purpose uses either word for people or their ideas, out of {n:,} on the Gates Foundation’s own list. Bar length is dollars committed.'
y=runs(M,y,[(sub,inter(66),INK2)],W-2*M,84);el(sub,f'{n:,} rows; heading "Updated 15 December, 2026"',LIST,LISTF,'whole file, column PURPOSE, build/count.py')
y+=44;d.rectangle([M,y,W-M,y+3],fill=LINE)
# ---- the two halves
HF,QF,QB,SF=inter(60,600),inter(76),inter(76,700),serif(100,680);QL,HL=93,88
def head(x,y,side,H,verdict,span,width):
    s=S[side];total=usd(s['usd_committed']);assert int(s['grants'])==len(H) and int(s['usd_committed'])==sum(int(g['usd_committed']) for g in H)
    y=runs(x,y,[(verdict,SF,COL[side])],width,106);t=f'{total} together, {span}';y=runs(x,y+82,[(t,inter(62,600),INK2)],width,76)-82
    el(verdict,'the purposes of these grants, below',LIST,'tables/the_seven.tsv','rows '+side);el(t,' + '.join(usd(g['usd_committed']) for g in H),LIST,'tables/sums.tsv','row '+side);return y+82
def quote(g):
    a,b,k=CUT[g['grant_id']];p=g['purpose'];i=p.index(a);j=p.index(b,i)+len(b);q=p[i:j];assert p.count(a)==1 and k in q
    pre='“'+('… ' if i else '');post=(' …' if j<len(p) else '')+'”';u,v=q.split(k,1);return pre+u,k,v+post,pre+q+post
def rows(x,y,L,width,last=0):
    """one row for each group of grants: the same words of the same grantee stand once, with every date and sum"""
    for H in L:
        if last and H is L[-1]:width=last   # below the short bars the last row may run on
        c=COL[H[0]['side']];who=H[0]['grantee'].replace(' Inc.','');parts=[];Q={quote(g)[3] for g in H};assert len(Q)==1 and len({g['grantee'] for g in H})==1
        for g in H:
            a,b=map(int,g['month'].split('-'));date=f'{MON[b-1]}\u00a0{a}';parts+=[(date+'  ',HF,c),(usd(g['usd_committed'])+'   ',HF,INK)];ad,f=src(g)
            el(date.replace('\u00a0',' '),g['month'],ad,f,'Date; list, column DATE COMMITTED, '+g['grant_id']);el(usd(g['usd_committed']),usd(g['usd_committed']),ad,f,'Committed amount; list, column AMOUNT COMMITTED, '+g['grant_id']);el(who,g['grantee'],ad,f,'head of the page');el(quote(g)[3],g['purpose'],ad,f,'Purpose; list, column PURPOSE, '+g['grant_id'])
        y=runs(x,y,parts+[(who.replace(' ','\u00a0'),HF,INK2)],width,76);u,k,v,_=[t.replace('through education','through\u00a0education').replace('implement them','implement\u00a0them') for t in quote(H[0])];y=runs(x,y+HL,[(u,QF,INK),(k,QB,c),(v,QF,INK)],width,QL)
        y+=GAP
    return y-GAP
GAP=112;BW=66;TAG=inter(60,700)
top=y;qx=round(X(P[-1]['month'])+BW/2+110);yh=head(M,top+130,'progressive',P,'3 grants back “progressive” union locals, states and ideas','the last with\u00a0that\u00a0word\u00a0in\u00a02014',qx-M-100);yq=rows(qx,top+112,[[g] for g in P],W-M-qx)
axis=max(yq+80,yh+150+round(PXM*1.000561))
AXH=100
def million(y,x0,x1,lab):
    for x in range(int(x0),int(x1),26):d.rectangle([x,y-1,min(x+12,x1),y+2],fill='#b9b3a4')
def bar(g,up):
    v=round(PXM*int(g['usd_committed'])/1e6);x=X(g['month']);c=COL[g['side']];a=axis if up else axis+AXH
    d.rectangle([x-BW/2,a-v if up else a,x+BW/2,a if up else a+v],fill=c);yr=g['month'][:4];s=yr if up else '’'+yr[2:]
    text(x,a-v-22 if up else a+v+66,s,TAG,c,'ms');el(f'bar {yr}, {"up" if up else "down"}, {v} px, {usd(g["usd_committed"])}',usd(g['usd_committed']),*src(g),f'{PXM} px a $1,000,000; middle of {g["month"]} on the time line');el(s,g['month'],*src(g),'Date')
xr=X(P[-1]['month'])+BW/2+30
million(axis-PXM,M,xr,0);t='$1M';text(M,axis-PXM+68,t,inter(56),MUTED);el(t+' (dotted line, upper half)','scale','','build/draw.py',f'{PXM} px')
for g in P:bar(g,1)
d.rectangle([M,axis,W-M,axis+4],fill=INK);d.rectangle([M,axis+AXH-4,W-M,axis+AXH],fill=INK)
for yr in(2010,2015,2020,2025):x=M+(yr+.5-AX0)*(W-2*M)/(AX1-AX0);text(x,axis+72,str(yr),inter(62,500),INK2,'ms');el(f'{yr} (time line)','scale','','build/draw.py','middle of the year')
a2=axis+AXH;xl=X(C[0]['month'])-BW/2;bw=round(xl-M-40)
yh2=head(M,a2+128,'conservative',C,'4 grants pitch foreign aid to “conservatives”','the first with that word in 2022',bw)
yq2=rows(M,yh2+124,[[C[0],C[2]],[C[1]],[C[3]]],bw,round(X(C[1]['month'])-BW/2-M))
million(a2+PXM,xl-40,W-M,0);text(W-M,a2+PXM-22,t,inter(56),MUTED,'rs');el(t+' (dotted line, lower half)','scale','','build/draw.py',f'{PXM} px')
for g in C:bar(g,0)
y=max(yq2,a2+round(PXM*1.186)+66)+56;d.rectangle([M,y,W-M,y+3],fill=LINE)
# ---- foot
AR,CL=S['American Enterprise Institute, original research and analysis'],S['Center for American Progress, after April 2014'];NUM={3:'three'}
FG=T('foot_grants.tsv');KY=[g['month'][:4] for g in FG if g['grantee']=='Kyle House Group'];assert len(KY)==2
A,CP=S['American Enterprise Institute'],S['Center for American Progress'];mil=lambda r:f"${int(r['usd_committed'])/1e6:.1f} million"
F1=f"The American Enterprise Institute, a conservative think tank, has {A['grants']} grants, {mil(A)}, {NUM[int(AR['grants'])]} of them for “original research and analysis”. The Center for American Progress has {CP['grants']}, {mil(CP)}, {CL['grants']} of them after April 2014. Kyle House Group also had grants in {KY[0]} and {KY[1]} to “educate policymakers”, with no side named."
F2=f"Left out: five more that say “progressive” of a faith-based approach to sanitation, dialogues on STEM education, a pump, a reactor and a student’s pace. Committed is not paid. Source: the foundation’s list of Dec. 15, 2026."
assert len(O)==5
y=runs(M,y+86,[(F1,inter(66,500),INK2)],W-2*M,82);y=runs(M,y+90,[(F2,inter(66),INK2)],W-2*M,82)
el(F1,f"{A['grants']} rows, {usd(A['usd_committed'])}; {CP['grants']} rows, {usd(CP['usd_committed'])}; “American conservative think tank”: papers/aei_wikipedia.html; "+' / '.join(f"{g['grant_id']}, {g['month']}, {g['grantee']}, {usd(g['usd_committed'])}: {g['purpose']}" for g in FG),LIST,'tables/sums.tsv',"rows American Enterprise Institute, Center for American Progress; tables/foot_grants.tsv, all rows; pages papers/live_opp52995.html, papers/live_opp1126849.html")
el(F2,' / '.join(o['purpose'] for o in O),LIST,'tables/other_progressive.tsv','all five rows')
H=y+72;im=im.crop((0,0,W,H));bad=[b for b in BOX if b[1][0]<M-6 or b[1][2]>W-M+6 or b[1][3]>H]
hit=[(p[0],q[0]) for i,p in enumerate(BOX) for q in BOX[i+1:] if min(p[1][2],q[1][2])-max(p[1][0],q[1][0])>4 and min(p[1][3],q[1][3])-max(p[1][1],q[1][1])>4]
im.save(OUT/'2_PICTURE_1.png');[im.resize((w,round(H*w/W)),Image.LANCZOS).save(OUT/f'look_{w}.png') for w in(390,1000)]
(D/'ELEMENTS.tsv').write_text('\n'.join('\t'.join(' '.join(str(c).split()) for c in r) for r in [('on the picture',"the paper's exact words",'address','saved file','place')]+E)+'\n',encoding='utf-8')
print(W,H,round(H/W,3),'outside:',bad,'touching:',hit);print('draw: PASS' if not bad and not hit and H/W<=1.25 else 'draw: FAIL')
