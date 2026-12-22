"""Adds up the division's grants. Writes tables/sums.tsv, by_year.tsv, largest_groups.tsv and grants_about_lawmakers.tsv, or compares them with --check, and looks whether the README gives the same numbers."""
import collections,csv,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
G=L('grants');u=lambda q:sum(int(r['usd']) for r in q);A=[r for r in G if r['division']=='this division alone'];M=('World Health Organization','The Global Fund to Fight AIDS, Tuberculosis and Malaria')
LAW=re.compile(r'(?i)policy.?makers?|lawmakers?|legislators?|members of congress|congressional|parliament');W=[r for r in G if LAW.search(r['purpose'])];WA=[r for r in W if r in A]
if len({r['grant_id'] for r in G})!=len(G):e.append('a grant stands twice')
S=[('what','grants','usd','first','last')]
for n,q in(('this division alone',A),('with the grants it shares with other divisions',G),('this division alone, without the World Health Organization and the Global Fund',[r for r in A if r['grantee'] not in M]),('this division alone, since 2025',[r for r in A if r['committed']>='2025']),('this division alone, purpose names policymakers, lawmakers, Congress or parliament',WA),('the same, with shared grants',W)):S.append((n,len(q),u(q),min(r['committed'] for r in q),max(r['committed'] for r in q)))
Y=[('year','grants','usd')]+[(y,len(q),u(q)) for y in range(1999,2027) for q in[[r for r in A if r['committed'][:4]==str(y)]]]
c=collections.defaultdict(list)
for r in A:c[r['grantee']].append(r)
B=[('place','group','grants','usd')]+[(i,k,len(q),u(q)) for i,(k,q) in enumerate(sorted(c.items(),key=lambda x:(-u(x[1]),x[0]))[:20],1)]
P=[tuple(G[0].keys())]+[tuple(r.values()) for r in W]
I={r['grant_id']:r for r in G}
for r in L('scenes'):
    g=I.get(r['grant_id'])
    if not g or (g['committed'],g['usd'],g['grantee'])!=(r['committed'],r['usd'],r['grantee']) or r['words'] not in g['purpose'] or g['division']!=r['division']:e.append('scene '+r['grant_id'])
t=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
if t:
    m=lambda v:f'${v/1e6:,.1f} million'
    for w in(f'{len(A):,} grants',m(u(A)),f'{len(G):,} grants',m(u(G)),m(S[3][2]),f'{len(WA)} grants',m(u(WA)),m(S[4][2])):
        if w not in t:e.append('README lacks '+w)
    tb=m(sum(int(r['usd']) for r in A if r['topic']=='Tobacco Control'))
    if tb not in (H/'LIMITS.md').read_text(encoding='utf-8'):e.append('LIMITS lacks '+tb)
    for x in B[1:11]:
        if f'| {x[0]} | {x[1]} | {x[2]} | ${x[3]:,} |' not in t:e.append('README row '+x[1])
    for r in L('scenes'):
        if f"${int(r['usd']):,}" not in t or r['words'] not in t:e.append('README scene '+r['grant_id'])
for n,x in(('sums',S),('by_year',Y),('largest_groups',B),('grants_about_lawmakers',P)):
    o='\n'.join('\t'.join(map(str,q)) for q in x)+'\n';p=T/(n+'.tsv')
    if '--check' in sys.argv:
        if p.read_text(encoding='utf-8')!=o:e.append(n+'.tsv differs')
    else:
        p.write_text(o,encoding='utf-8')
        if n!='grants_about_lawmakers':print(o)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
