"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv,sys
from pathlib import Path
m=lambda v:f"${int(v)/1e6:,.1f} million" if int(v)>=1e6 else f"${int(v):,}"
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'build'));sys.dont_write_bytecode=True
from from_list import maker,MINISTRY,MAKERS
rd=lambda n:list(csv.DictReader(open(P/'tables'/f'{n}.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));s=lambda R:sum(int(r['usd_committed']) for r in R);n=lambda R:sum(int(r['grants']) for r in R)
Y,C,M,B,K,Q=map(rd,('both_ways_to_count','companies','health_ministries','other_public_health_bodies','company_grants','ministry_grants'));D=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
big=[r for r in C if r['large_american_european_or_japanese']=='yes'];nm=lambda R:{x for r in R for x in r['names_on_the_list'].split(' | ')}
ok(len({r['grant_id'] for r in K+Q})==len(K)+len(Q),'a grant twice')
for y,a,b,c in((Y[0],len(nm(C)),n(C),s(C)),(Y[1],len(M),n(M),s(M)),(Y[2],len(nm(big)),n(big),s(big)),(Y[3],len(M)+len(B),n(M)+n(B),s(M)+s(B))):
    ok((int(y['names']),int(y['grants']),int(y['usd_committed']))==(a,b,c),y['side']);ok(f"| {a} | {b} | **${c/1e6:,.1f} million** |" in D or f"| {a} | {b} | ${c/1e6:,.1f} million |" in D,'page '+y['side'])
for r in C:
    k=[x for x in K if x['company']==r['company']];ok((len(k),s(k))==(int(r['grants']),int(r['usd_committed'])) and {x['grantee'] for x in k}=={x for x in r['names_on_the_list'].split(' | ')},r['company']);ok(all(maker(x['grantee'])[0]==r['company'] for x in k),'name of '+r['company']);ok(f"| {r['company']} | {'x' if r in big else ''} | {r['names_on_the_list'].replace(' | ','; ')} | {r['grants']} | {m(r['usd_committed'])} |" in D,'row '+r['company'])
for r in M:
    k=[x for x in Q if x['grantee']==r['name']];ok((len(k),s(k))==(int(r['grants']),int(r['usd_committed'])) and MINISTRY.search(r['name']),r['name']);ok(f"| {r['name']} | {r['country'].split(',')[0]} | {r['grants']} | {m(r['usd_committed'])} |" in D,'row '+r['name'])
ok((len(K),s(K),len(Q),s(Q))==(n(C),s(C),n(M),s(M)),'grants');ok(not {r['name'] for r in M}&{r['name'] for r in B},'on both sides');ok(len(C)==len(MAKERS),'a maker without a grant')
ok(s(C)>s(M) and s(big)>s(M)+s(B),'the finding');ok('$1.1 billion' in D and round(s(C)/1e8)==11 and '$154 million' in D and round(s(M)/1e6)==154,'the card');ok(f'## The {len(C)} companies' in D and f'## The {len(M)} health ministries' in D and f'only the {len(big)} large' in D and f'for {len(C)} makers' in L and f'names all {len(B)}.' in L,'numbers in the text')
N=rd('two_makers_not_counted');p={r['company']:int(r['usd_committed']) for r in C};g={r['name']:int(r['usd_committed']) for r in B};z=lambda w:sum(int(r['usd_committed']) for r in N if r['grantee']==w);bio,inv=z('PT. Bio Farma (Persero)'),z('Inventprise, Inc.');two=g['The Government of the Federal Republic of Nigeria'],g['Kano State Government'];A=(P/'ALT__v2.txt').read_text(encoding='utf-8')
ok(p['Pfizer']>s(M) and f"more committed to it than all 19 ministries together: {m(p['Pfizer'])} against {m(s(M))}." in D and len(M)==19,'the second card');ok(max(int(r['usd_committed']) for r in K if r['company']=='Pfizer')==100000000 and "of Pfizer's four grants is $100,000,000" in D and [r['grants'] for r in C if r['company']=='Pfizer']==['4'],'the grant to Pfizer')
ok(not {r['grant_id'] for r in N}&{r['grant_id'] for r in K+Q} and min(bio,inv)>p['Novavax'] and f'has {m(bio)} on the same list and Inventprise {m(inv)}' in L,'the two makers not counted');ok(f"of Nigeria ({m(two[0])}) and of Kano State ({m(two[1])}) the ministries would have {m(s(M)+sum(two))}, more than Pfizer's {m(p['Pfizer'])}" in L and s(M)+sum(two)>p['Pfizer'] and f'With all {len(B)} other public bodies, those two governments among them, they would have {m(s(M)+s(B))}.' in L and f"instead of {m(p['GSK'])}" in L,'the second card in LIMITS.md')
ok(all(f"{r['company']} {m(r['usd_committed'])}" in A for r in C[:12]) and m(s(M)) in A and f'${s(C[12:])/1e6:.0f} million together' in A,'ALT__v2.txt')
print(len(C),'companies',s(C),len(M),'ministries',s(M));print('count: PASS')
