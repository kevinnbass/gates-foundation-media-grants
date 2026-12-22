"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];rd=lambda n:list(csv.DictReader(open(P/'tables'/f'{n}.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));s=lambda R:sum(int(r['usd_committed']) for r in R)
import sys;sys.path.insert(0,str(P/'build'));sys.dont_write_bytecode=True
from from_list import vaccine,water,NOT
Y,V,W,X,T=map(rd,('ways_to_count','grants_that_name_vaccines','grants_that_name_water','left_out','water_sanitation_and_hygiene_topic'));A=int(Y[0]['usd_committed']);D=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
ok(int(Y[0]['grants'])==42796 and A==105742498514,'the whole list');ok(all(vaccine(r['purpose']) for r in V),'a row without vaccines');ok(all(water(r['purpose']) for r in W),'a row without water');ok(all(re.search('water',r['purpose'],re.I) and not water(r['purpose']) for r in X),'left out');ok(all('Water, Sanitation and Hygiene' in r['topic'].split('|') for r in T),'topic')
for y,R in((Y[1],V),(Y[5],W),(Y[8],T)):
    ok(len({r['grant_id'] for r in R})==len(R),'a grant twice');ok((int(y['grants']),int(y['usd_committed']))==(len(R),s(R)),y['what_is_counted']);ok(y['of_every_100_dollars']==f"{100*s(R)/A:.2f}",'share');x=f"{len(R):,} | ${s(R)/1e6:,.1f} million | ${y['of_every_100_dollars']} |";ok(R is T or f"| {y['word']} | {x}\n" in D,'page '+y['word']);ok(R is not T or f"It holds {len(R)} grants with ${s(R)/1e6:,.1f} million, ${y['of_every_100_dollars']} of every $100.**" in D,'topic on the page')
g=lambda f,R:(len([r for r in R if f(r['purpose'])]),s([r for r in R if f(r['purpose'])]));y=lambda i:(int(Y[i]['grants']),int(Y[i]['usd_committed']))
ok(g(lambda p:re.search(r'\bvaccines?\b',p,re.I),V)==y(2),'only vaccine');ok(g(lambda p:re.search(r'\bwater\b',NOT.sub(' ',p),re.I),W)==y(6),'only water');ok((len(W)+len(X),s(W)+s(X))==y(7),'every word with water');i={r['grant_id'] for r in W};no=[r for r in T if r['grant_id'] not in i]
ok((len(W)+len(no),s(W)+s(no))==y(9),'topic or word');ok(f'In {len(no)} of them' in D and f"${s(no)/1e6:,.1f} million" in D,'topic without the word');ok(f"{len(X)} grants have a word" in D and f"${s(X)/1e6:,.1f} million" in D,'left out on the page');ok(len(i&{r['grant_id'] for r in V})==7,'both words')
ok(all(f"| {r['what_is_counted']} | {int(r['grants']):,} | ${int(r['usd_committed'])/1e6:,.1f} million | ${r['of_every_100_dollars']} |" in D for r in Y[1:]),'other ways');ok(17<float(Y[2]['of_every_100_dollars'])<20 and .45<=float(Y[6]['of_every_100_dollars'])<=.55,'about');ok(D.startswith('# Of every $100 the Gates Foundation has committed, $18 is') and round(100*s(V)/A)==18 and .45<=100*s(W)/A<=.55,'title')
ok(f"it is ${Y[3]['of_every_100_dollars']} of" in L and f"it is {Y[6]['of_every_100_dollars'][2:]} cents" in L and f"has ${Y[8]['of_every_100_dollars']} of" in L and f"it is ${Y[9]['of_every_100_dollars']}." in L,'limits');ok([round(int(r['usd_committed'])/1e6) for r in V if r['grantee']=='Gates Medical Research Institute'][:2]==[844,475],'institute')
top=round(100*s(V[:75])/s(V));ok(f'hold {top}% of that money' in D,'what was read')
for R in(V,W):
    for r in R[:5]:ok(r['purpose'][:90] in D and f"${int(r['usd_committed'])/1e6:,.1f} million" in D,'largest')
print(len(V),'grants name vaccines,',len(W),'name water');print('count: PASS')
