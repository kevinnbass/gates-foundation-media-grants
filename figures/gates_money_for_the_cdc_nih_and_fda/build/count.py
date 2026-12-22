"""Adds up the grants. Writes tables/sums.tsv and by_year.tsv, or compares them with --check, and looks whether the README gives the same numbers."""
import csv,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
G=L('grants');B=L('tb_alliance_grants');u=lambda q:sum(int(r['usd']) for r in q)
if len({r['grant_id'] for r in G+B})!=len(G)+len(B):e.append('a grant stands twice')
S=[('agency','to','usd','grants','first','last')]
for a in('NIH','CDC','FDA'):
    for k in('its foundation','the agency'):
        q=[r for r in G if r['agency']==a and r['to']==k];S.append((a,k,u(q),len(q),min(r['committed'] for r in q),max(r['committed'] for r in q)))
for n,q in(('all three foundations',[r for r in G if r['to']=='its foundation']),('all three agencies',[r for r in G if r['to']=='the agency']),('everything',G),('everything without the largest grant',sorted(G,key=lambda r:int(r['usd']))[:-1]),('TB Alliance',B),('TB Alliance, up to August 2019',[r for r in B if r['committed']<='2019-08'])):S.append((n,'',u(q),len(q),min(r['committed'] for r in q),max(r['committed'] for r in q)))
Y=[('year','usd','grants')]+[(y,u(q),len(q)) for y in range(1999,2027) for q in[[r for r in G if r['committed'][:4]==str(y)]]]
if u(G)!=sum(x[1] for x in Y[1:]):e.append('years')
F=[r for r in G if 'FDA review division' in r['purpose']]
if len(F)!=1 or (F[0]['usd'],F[0]['committed'],F[0]['months'])!=('315866','2014-10','28'):e.append('the fellow')
t=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
if t:
    for x in S[1:]:
        w=f'${x[2]/1e6:,.1f} million'
        if w not in t:e.append(f'README lacks {w} ({x[0]} {x[1]})')
    for w in(f'{len(G)} grants','$315,866'):
        if w not in t:e.append('README lacks '+w)
for n,x in(('sums',S),('by_year',Y)):
    o='\n'.join('\t'.join(map(str,q)) for q in x)+'\n';p=T/(n+'.tsv')
    if '--check' in sys.argv:
        if p.read_text(encoding='utf-8')!=o:e.append(n+'.tsv differs')
    else:p.write_text(o,encoding='utf-8');print(o if n=='sums' else '')
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
