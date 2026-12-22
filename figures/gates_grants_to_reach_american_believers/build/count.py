"""Counts the grants from the two runs. Writes tables/sums.tsv and by_year.tsv, or compares them with --check, and looks whether README and LIMITS give the same numbers."""
import csv,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
A=L('all_229_readings');G=L('counted_grants');u=lambda q:sum(int(r['usd']) for r in q);hard=lambda r:'yes' in(r['run_1_hard'],r['run_2_hard'])
if any(r['run_1_counts']!=r['run_2_counts'] for r in A):e.append('the two runs differ')
if len({r['grant_id'] for r in A})!=len(A):e.append('a grant stands twice')
C=[r for r in A if r['run_1_counts']=='yes'==r['run_2_counts']]
if [(r['grant_id'],r['committed'],r['usd'],r['purpose']) for r in C]!=[(r['grant_id'],r['committed'],r['usd'],r['purpose']) for r in G]:e.append('counted_grants.tsv is not the counted part of the readings')
if any(r['word_of_faith_in_the_purpose']!='yes' for r in C):e.append('a counted grant without a word of faith')
O=lambda q:[r for r in q if r['committed']<'2024'];N=lambda q:[r for r in q if r['committed']>='2024'];W=C+[r for r in A if hard(r) and r not in C];X=[r for r in C if not hard(r)]
R=[('what','grants_2006_to_2023','usd_2006_to_2023','grants_since_2024','usd_since_2024')]+[(n,len(O(q)),u(O(q)),len(N(q)),u(N(q))) for n,q in(('counted',C),('without the hard ones',X),('with every hard one added',W))]
Y=[('year','grants','usd')]+[(y,len(q),u(q)) for y in range(2006,2027) for q in[[r for r in C if r['committed'][:4]==str(y)]]]
B=[r for r in C if r['grant_id'] in('INV-071206','INV-075797','INV-086245')];Z=[r for r in C if r['committed']>='2026'];M=[r for r in Z if 'maternal and child survival' in r['purpose'].lower()]
if 2*u(B)<=u(N(C)):e.append('three grants are not more than half')
if any('foreign aid' in r['purpose'].lower() for r in Z):e.append('a grant of 2026 says foreign aid')
if any(not(b[2]<b[4] and b[1]<b[3]) for b in R[1:]):e.append('the rise does not hold in every cut')
if not 20e6<u(X)<21e6 or len([r for r in C if hard(r)])!=9:e.append('more than $20 million, nine hard ones')
t=(H/'README.md').read_text(encoding='utf-8');l=(H/'LIMITS.md').read_text(encoding='utf-8')
for w in(f'| {len(O(C))} | {len(N(C))} | {len(C)} |',f'| ${u(O(C)):,} | ${u(N(C)):,} | ${u(C):,} |',f'| {len(O(X))} | {len(N(X))} | {len(X)} |',f'| {len(O(W))} | {len(N(W))} | {len(W)} |',f'| ${u(O(X)):,} | ${u(N(X)):,} | ${u(X):,} |',f'| ${u(O(W)):,} | ${u(N(W)):,} | ${u(W):,} |','committed more than $20 million',f'all {len(A)} grants'):
    if w not in t:e.append('README lacks '+w)
for r in C:
    if f"| {r['committed']} | ${int(r['usd']):,} | {r['grantee']} | {r['purpose']} |" not in t:e.append('README row '+r['grant_id'])
for w in(f'${u(B):,} together',f'None of the {len(Z)} grants of 2026',f'{len(M)} of them say',f'{sum(map(hard,A))} rows were hard'):
    if w not in l:e.append('LIMITS lacks '+w)
for n,x in(('sums',R),('by_year',Y)):
    o='\n'.join('\t'.join(map(str,q)) for q in x)+'\n';p=T/(n+'.tsv')
    if '--check' in sys.argv:
        if p.read_text(encoding='utf-8')!=o:e.append(n+'.tsv differs')
    else:p.write_text(o,encoding='utf-8');print(o)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
