#!/usr/bin/env python3
"""python3 -I build/check.py : reads the finished picture and ELEMENTS.tsv, not the drawing program. Bars are measured in the pixels; quotes and sums are looked for on the saved pages. Ends "check: PASS"."""
import csv,html,re,sys
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent.parent;im=Image.open(D/'out/2_PICTURE_1.png').convert('RGB');W,H=im.size;bad=0
def say(n,b):global bad;bad+=not b;print('ok ' if b else 'BAD',n)
page=lambda f:' '.join(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style|noscript).*?</\1>',' ',(D/f).read_text(encoding='utf-8',errors='replace')))).split())
def on(quote,f):return quote.strip('“”').replace('…','').strip() in page(f)
E=list(csv.DictReader(open(D/'ELEMENTS.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
Q=[e for e in E if e['place'].startswith('Purpose')]
for e in Q:say('quote on its page: '+e['on the picture'][:60],on(e['on the picture'],e['saved file']) and e["the paper's exact words"] in page(e['saved file']))
say('a quote with one word changed is refused',not on(Q[0]['on the picture'].replace('capacity','power'),Q[0]['saved file']))
for e in E:
    if e['place'].startswith('Committed'):say(e['on the picture']+' on '+e['saved file'],'Committed amount '+e['on the picture'] in page(e['saved file']))
G=list(csv.DictReader(open(D/'tables/the_seven.tsv',encoding='utf-8'),delimiter='\t'));col={'progressive':(39,90,130),'conservative':(176,65,48)}
px=im.load();L=[]
for g in G:
    y,m=map(int,g['month'].split('-'));x=round(135+(y+(m-.5)/12-2005)*2730/22);c=col[g['side']];best=run=0
    for j in range(H):
        run=run+1 if all(px[x+k,j]==c for k in(-24,0,24)) else 0;best=max(best,run)
    L.append(best/int(g['usd_committed'])*1e6);say(f"{g['month']} {best} pixels, ${int(g['usd_committed']):,}",abs(best-620*int(g['usd_committed'])/1e6)<=2)
say('no taller than 1.25',H/W<=1.25);print('check: PASS' if not bad else 'check: FAIL');sys.exit(bad>0)
