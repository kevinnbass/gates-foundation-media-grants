"""python3 -IB build/count.py --check [--papers FOLDER]   adds up the tables again and looks whether README and LIMITS give the same numbers. Last line: count: PASS"""
import csv,hashlib,html,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(H/'build'));import from_list as F
L=lambda n:list(csv.DictReader(open(H/'tables'/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
Y,C,A,B,D,G,X,W=map(L,('by_year','grants_that_name_climate','grants_that_name_ai','grants_that_name_both','added_by_the_wider_rule','ai_groups','left_out','words'))
t,l=((H/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md'));m=lambda v:f"${int(v)/1e6:,.1f} million";usd=lambda T:sum(int(r['usd_committed']) for r in T);ids=lambda T:{r['grant_id'] for r in T}
for n,T,f in(('climate',C,lambda p:F.climate(p)),('AI',A,lambda p:F.ai(p)),('both',B,lambda p:F.climate(p) and F.ai(p)),('wider',D,lambda p:F.wide(p) and not F.climate(p))):
    if len(ids(T))!=len(T):e.append('a grant twice, '+n)
    if any(not f(r['purpose']) for r in T):e.append('a row without the word, '+n)
    if ids(T)&{r['grant_id'] for r in X if r['left_out_of']==({'climate':'climate','AI':'AI'}.get(n,'the wider rule'))}:e.append('a left out grant is counted, '+n)
if ids(B)!=ids(C)&ids(A):e.append('both')
known={**F.NOT_CLIMATE,**F.OTHER,**F.NOT_WIDE}
if ids(X)!=set(known) or any(r['why']!=known[r['grant_id']] for r in X):e.append('left out')
for r in Y:
    for k,T in(('climate',C),('ai',A),('both',B),('climate_wider_rule',C+D)):
        q=[x for x in T if x['month'][:4]==r['year']]
        if (len(q),usd(q))!=(int(r[k]),int(r[k+'_usd'])):e.append(k+' in '+r['year'])
    if f"| {r['year']} | {m(r['climate_usd'])} | {r['climate']} | {m(r['ai_usd'])} | {r['ai']} | {m(r['climate_wider_rule_usd'])} | {m(r['both_usd'])} |" not in t:e.append('README lacks the row of '+r['year'])
if {r['year']:int(r['ai']) for r in Y if r['year']>='2019'}!={'2019':7,'2020':2,'2021':3,'2022':10,'2023':107,'2024':89,'2025':158,'2026':251}:e.append('AI is not what the page on "Black" and AI has')
y={r['year']:r for r in Y};late=[r for r in A if r['month']>='2024'];S=usd(late)
for r in G:
    q=[x for x in late if x['group_2024_to_2026']==r['group']]
    if (len(q),usd(q))!=(int(r['grants']),int(r['usd'])) or any(usd([x for x in q if x['month'][:4]==k])!=int(r['usd_'+k]) for k in('2024','2025','2026')):e.append('group '+r['group'])
    if f"| {r['group']} | {r['grants']} | {m(r['usd'])} | {round(100*int(r['usd'])/S)}% | {m(r['usd_2026'])} |" not in t:e.append('README lacks '+r['group'])
if sum(int(r['grants']) for r in G)!=len(late):e.append('a grant without a group')
g={r['group']:r for r in G};three=('health and medicine','farming and weather','schools and colleges');sh=lambda n,k,T:round(100*sum(int(g[x][k]) for x in n)/T)
if any(int(r['ai_usd'])<=int(r['climate_wider_rule_usd']) for r in Y if r['year']>='2024') or any(int(r['ai_usd'])>=int(r['climate_usd']) for r in Y if '2018'<=r['year']<='2023'):e.append('the crossing')
if not 6<=int(y['2026']['ai_usd'])/int(y['2026']['climate_usd'])<6.5:e.append('six times')
R=[r for r in late if re.search(r'(?i)risks of (artificial intelligence|AI)\b',r['purpose'])]
if [r['grant_id'] for r in R]!=['INV-110367']:e.append('the risks of AI')
z=max((r for r in C if r['month'][:4]=='2020'),key=lambda r:int(r['usd_committed']));w=max((r for r in A if r['month'][:4]=='2026'),key=lambda r:int(r['usd_committed']))
r0=lambda k,c:f"{int(y[k][c])/1e6:.0f}"
for a,x in((t,f"grants that name climate had ${r0('2021','climate_usd')} million and grants that name AI ${r0('2021','ai_usd')} million. In 2026 it is ${r0('2026','climate_usd')} million and ${r0('2026','ai_usd')} million"),(t,f"fell to {m(y['2024']['climate_usd'])} in 2024 and was back at {m(y['2025']['climate_usd'])} in 2025"),(t,f"from {y['2021']['climate']} in 2021 to {y['2025']['climate']} in 2025. In 2026 it is {y['2026']['climate']}."),(t,f"{sh(three,'usd',S)} percent of it. One grant of {len(late)} since 2024"),(t,f"it has {m(y['2026']['ai_usd'])} against {m(y['2026']['climate_wider_rule_usd'])}"),(t,f"alone are {sh(three[:2],'usd',S)} percent of the three years and {sh(three[:2],'usd_2026',int(y['2026']['ai_usd']))} percent of 2026"),(t,f"{y['2021']['ai']} grants in 2021, {y['2026']['ai']} in 2026"),
    (l,', '.join(f"{m(y[k]['climate_usd'])} in {k}" for k in('2021','2022','2023','2024','2025','2026'))),(l,f"One climate grant of {m(z['usd_committed'])} makes most of 2020"),(l,f"the biggest AI grant is {m(w['usd_committed'])}"),(l,f"Seven grants name both** and are in both lines, {m(usd(B))} together"),(l,f"less {len(F.NOT_CLIMATE)} grants"),(l,f"{len(F.OTHER)} grants are left out"),(l,f"{len(F.NOT_WIDE)} grants where carbon"),
    *((t,f"${int(r['usd_committed']):,} | {r['purpose']} |") for r in sorted(late,key=lambda r:-int(r['usd_committed']))[:10]),*((t,f"${int(r['usd_committed']):,} | {r['why']} |") for r in X if r['left_out_of']!='the wider rule')):
    if x not in a:e.append('lacks: '+x[:90])
if len(B)!=7 or 2*int(z['usd_committed'])<int(y['2020']['climate_usd']):e.append('seven, or most of 2020')
v=[r['words'].lower().rstrip('.') for r in W]
for a in(t,l):
    for x in [q for k in a.split('\n') for q in k.split('"')[1::2] if len(q)>11]+[k[2:] for k in a.split('\n') if k.startswith('> ')]:
        if x.lower().rstrip('.') not in v and x.lower() not in('global warming','artificial intelligence','machine learning'):e.append('no source for the words '+x[:60])
for r in csv.DictReader(open(H/'sources.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if '--papers' in sys.argv:
        f=[p for p in Path(sys.argv[sys.argv.index('--papers')+1]).iterdir() if hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']]
        if not f:e.append('no paper for '+r['source_id']);continue
        s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',f[0].read_text(encoding='utf-8')))).replace('\u2019',"'")
        e+=['not in the paper: '+q['words'][:60] for q in W if q['source_id']==r['source_id'] and q['words'].replace('\u2019',"'").lower() not in s.lower()]
for x in (H/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
    d,n=x.split('  ',1)
    if hashlib.sha256((H/n).read_bytes()).hexdigest()!=d:e.append('changed file '+n)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
