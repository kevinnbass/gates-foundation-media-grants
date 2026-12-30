#!/usr/bin/env python3
"""python3 -I build/count.py : reads the foundation's own download (papers/) and writes tables/the_seven.tsv, tables/other_progressive.tsv, tables/sums.tsv, tables/foot_grants.tsv.
Counted twice: by the csv module and by a plain word search over the raw lines; planted rows must move the count. Ends "count: PASS"."""
import csv,html,re,sys
from pathlib import Path
D=Path(__file__).resolve().parent.parent;CSV=D/'papers/gates_committed_grants_updated_2026-12-15.csv'
SIDE={'progressive':r'\bprogressives?\b','conservative':r'\bconservatives?\b'}
# the five grants whose "progressive" is no word about people or politics, each read whole; every other hit is drawn
OTHER={'OPP52284':'the name of talks on STEM education','OPP1012951':"a student's pace through college",'OPP1044560':'a pump','OPP1044586':'a reactor','INV-007481':'an approach in a sanitation campaign in India'}
def load():
    with open(CSV,encoding='utf-8-sig',newline='') as f:
        head=next(f).strip().strip('"');R=list(csv.DictReader(f))
    return head,R
usd=lambda r:round(float(r['AMOUNT COMMITTED'] or 0))
def hits(R,w):return [r for r in R if re.search(SIDE[w],html.unescape(r['PURPOSE']),re.I)]
def page_has(g,purpose,amount):
    t=(D/f'papers/{g.lower()}.html').read_text(encoding='utf-8',errors='replace');t=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style|noscript).*?</\1>',' ',t))).split())
    return ' '.join(purpose.split()) in t and f'Committed amount ${amount:,}' in t
def write(p,h,rows):p.write_text('\n'.join('\t'.join(map(str,r)) for r in [h]+rows)+'\n',encoding='utf-8')
def main():
    head,R=load();ok=[];chk=lambda n,b:(ok.append(b),print('ok ' if b else 'BAD',n))
    chk('heading of the list: '+head,head=='Updated 15 December, 2026');chk(f'{len(R):,} grants',len(R)==42864)
    P,C=hits(R,'progressive'),hits(R,'conservative')
    raw=CSV.read_text(encoding='utf-8-sig').split('\n')
    for w,H in(('progressive',P),('conservative',C)):   # second way: raw lines, purpose column only, by plain letters
        n=[l.split(',')[0] for l in raw if re.search(r'\b'+w+r's?\b',l,re.I)]; n=[g for g in n if g not in {r['GRANT ID'] for r in R if not re.search(w,r['PURPOSE'],re.I)}]
        chk(f'{w}: {len(H)} grants, raw lines {len(n)}',sorted(n)==sorted(r['GRANT ID'] for r in H))
    plant=dict(R[0],PURPOSE='to win over Conservatives');none=dict(R[0],PURPOSE='for the conservation of water, conservatively, progressively')
    chk('planted row is seen, near words are not',len(hits(R+[plant],'conservative'))==len(C)+1 and len(hits(R+[none],'conservative'))==len(C) and len(hits(R+[none],'progressive'))==len(P))
    chk('the five other uses are all on the list',set(OTHER)<={r['GRANT ID'] for r in P})
    rows=[]
    for w,H in(('progressive',[r for r in P if r['GRANT ID'] not in OTHER]),('conservative',C)):
        for r in sorted(H,key=lambda r:r['DATE COMMITTED']):
            a=r['DATE COMMITTED'].replace('-','/');chk(f"{r['GRANT ID']} on its own page: purpose and sum",page_has(r['GRANT ID'],r['PURPOSE'],usd(r)))
            rows.append([w,r['GRANT ID'],r['DATE COMMITTED'],r['GRANTEE'],r['GRANTEE CITY'],usd(r),r['PURPOSE'],f"https://www.gatesfoundation.org/about/committed-grants/{a}/{r['GRANT ID'].lower()}"])
    write(D/'tables/the_seven.tsv',['side','grant_id','month','grantee','city','usd_committed','purpose','address'],rows)
    write(D/'tables/other_progressive.tsv',['grant_id','month','grantee','usd_committed','what_the_word_is_about','purpose'],[[r['GRANT ID'],r['DATE COMMITTED'],r['GRANTEE'],usd(r),OTHER[r['GRANT ID']],r['PURPOSE']] for r in P if r['GRANT ID'] in OTHER])
    S=[['whole list',len(R),sum(map(usd,R))]]
    for w in SIDE:h=[x for x in rows if x[0]==w];S.append([w,len(h),sum(x[5] for x in h)])
    for g in('American Enterprise Institute','Center for American Progress'):
        h=[r for r in R if r['GRANTEE']==g];S.append([g,len(h),sum(map(usd,h))]);n=sum('"'+g+'"' in l.split('http')[0][:90] for l in raw);chk(f'{g}: {len(h)} grants, raw lines {n}',n==len(h))
    chk('no purpose of the American Enterprise Institute says conservative',not any(r['GRANTEE']=='American Enterprise Institute' for r in C))
    # the grants behind the foot: read out of the list by words and by month, each written down whole
    of=lambda n:sorted((r for r in R if r['GRANTEE']==n),key=lambda r:r['DATE COMMITTED'])
    F={'Center for American Progress, after April 2014':[r for r in of('Center for American Progress') if r['DATE COMMITTED']>'2014-04'],
       'American Enterprise Institute, original research and analysis':[r for r in of('American Enterprise Institute') if 'original research and analysis' in r['PURPOSE']],
       'Kyle House Group, educate policymakers':[r for r in of('Kyle House Group') if 'educate policymakers' in r['PURPOSE']]}
    for k,h in F.items():S.append([k,len(h),sum(map(usd,h))])
    n=sum('"Center for American Progress"' in l and (m:=re.search(r'"?(20\d\d)-(\d\d)"?,"?\d+"?,"?\d+"?,',l)) and (int(m[1]),int(m[2]))>(2014,4) for l in raw)
    chk(f"Center for American Progress after April 2014: {len(F['Center for American Progress, after April 2014'])}, raw lines {n}",n==len(F['Center for American Progress, after April 2014'])==17)
    n=sum('"American Enterprise Institute"' in l and 'original research and analysis' in l for l in raw);chk(f'original research and analysis: raw lines {n}',n==len(F['American Enterprise Institute, original research and analysis'])==3)
    k=F['Kyle House Group, educate policymakers'];n=sum('"Kyle House Group"' in l and 'to educate policymakers' in l for l in raw)
    chk(f'educate policymakers: raw lines {n}, 2015 and 2017, no side named',n==len(k)==2 and [r['DATE COMMITTED'][:4] for r in k]==['2015','2017'] and not any(re.search('conservative|progressive|republican|democrat',r['PURPOSE'],re.I) for r in k))
    chk('no purpose on the list says "progressives", a planted one is seen',not any(re.search(r'\bprogressives\b',r['PURPOSE'],re.I) for r in R) and bool(re.search(r'\bprogressives\b','for Progressives',re.I)))
    for g,p in(('OPP52995','live_opp52995'),('OPP1126849','live_opp1126849')):
        r=next(r for r in R if r['GRANT ID']==g);chk(g+' on its own page: purpose and sum',page_has(p,r['PURPOSE'],usd(r)))
    write(D/'tables/foot_grants.tsv',['what','grant_id','month','grantee','usd_committed','purpose'],[[k,r['GRANT ID'],r['DATE COMMITTED'],r['GRANTEE'],usd(r),r['PURPOSE']] for k,h in F.items() for r in h])
    write(D/'tables/sums.tsv',['what','grants','usd_committed'],S);[print(*s) for s in S];print('count: PASS' if all(ok) else 'count: FAIL');return not all(ok)
if __name__=='__main__':sys.exit(main())
