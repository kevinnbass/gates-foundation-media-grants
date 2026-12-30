"""Counts the tables of this page again and looks whether README and LIMITS give the same numbers and words. Last line: count: PASS"""
import csv,re,sys
from collections import Counter
from pathlib import Path
H=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(H/'build'));import from_list as F
L=lambda n:list(csv.DictReader(open(H/'tables'/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
Y,B,A,X,G,W,R=map(L,('by_year','grants_that_say_black','grants_that_say_ai','left_out','groups_since_february_2025','words','words_about_race'));t=(H/'README.md').read_text(encoding='utf-8');l=(H/'LIMITS.md').read_text(encoding='utf-8')
S={r['source_id']:r['address'] for r in csv.DictReader(open(H/'sources.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)}
norm=lambda p:re.sub(r'\s+',' ',p).strip().lower();y={r['year']:r for r in Y}
for T,k,f in((B,'black',lambda p:F.black(p)=='yes'),(A,'ai',F.ai)):
    if len({r['grant_id'] for r in T})!=len(T):e.append('a grant twice, '+k)
    if any(not f(r['purpose']) for r in T):e.append('a row without the word, '+k)
    for r in Y:
        H_=[q for q in T if q['month'][:4]==r['year']]
        if (len(H_),len({norm(q['purpose']) for q in H_}),sum(int(q['usd_committed']) for q in H_))!=(int(r[k]),int(r[k+'_different_sentences']),int(r[k+'_usd'])):e.append(k+' in '+r['year'])
if any(not(F.black(r['purpose'])=='left out' if r['why']=='an insect' else r['grant_id'] in F.OTHER and F.ai(r['purpose'])) for r in X) or {r['grant_id'] for r in X}&{r['grant_id'] for r in A}:e.append('left out')
if max(r['month'] for r in B)!='2025-01' or any(F.black(r['purpose'])!='no' or r['month']<'2025-02' for r in G):e.append('the last month')
if (R[0]['word'],R[0]['grants_2021'],R[0]['grants_since_february_2025'])!=('Black',y['2021']['black'],'0'):e.append('the words about race')
M='January February March April May June July August September October November December'.split();m=lambda s:M[int(s[5:7])-1]+' '+s[:4]
n4=sum(int(y[k]['black']) for k in('2020','2021','2022','2023'));u4=sum(int(y[k]['black_usd']) for k in('2020','2021','2022','2023'))
for w in(f"In 2021, {y['2021']['black']} Gates Foundation grants had the word \"Black\" in their purpose and {y['2021']['ai']} had AI. In 2026 it is {y['2026']['black']} and {y['2026']['ai']}",f"stands in {n4} grants, ${u4/1e6:,.1f} million together",f"{y['2026']['ai']} of {int(y['2026']['all_grants']):,}",*(f"| {r['year']} | {int(r['all_grants']):,} | {r['black']} | {r['black_different_sentences']} | {r['ai']} | {r['ai_different_sentences']} |" for r in Y),*(f"| {m(r['month'])} | {r['grantee']} | ${int(r['usd_committed']):,} | {r['purpose']} |" for r in G),*(f"| {r['word']} | {r['grants_2021']} | {r['grants_since_february_2025']} |" for r in R)):
    if w not in t:e.append('README lacks '+w[:70])
top=lambda k:Counter(norm(r['purpose']) for r in B if r['month'][:4]==k).most_common(1)[0][1]
for w in(f"went to {top('2021')} groups",f"stands in {top('2023')} grants",f"it is {y['2021']['black_different_sentences']} in 2021 and {y['2026']['black_different_sentences']} in 2026",f"{y['2023']['black']} grants in 2023, {y['2024']['black']} in 2024",f"{sum(r['why']=='an insect' for r in X)} grants on black soldier flies",f"{sum(r['why']!='an insect' for r in X)} grants are left out because the letters"):
    if w not in l:e.append('LIMITS lacks '+w)
if not 9.5<=100*int(y['2026']['ai'])/int(y['2026']['all_grants'])<=10.5:e.append('one in ten')
q=[w['words'] for w in W]
for w in W:
    if S.get(w['source_id'])!=w['address']:e.append('the address of '+w['source_id'])
for x in t.split('\n'):
    if x.startswith('> '):
        z=x[2:]
        for k in sorted(q,key=len,reverse=True):z=z.replace(k,'')
        if z.strip():e.append('no source for '+z[:60])
K=lambda x:x.strip(' .,')
for x in t.split('\n'):
    if x.startswith(('- **J','- **A')):
        for i,k in enumerate(x.split('"')):
            if i%2 and not any(K(k) in w for w in q):e.append('no source for the words '+k[:60])
if f"Many of the {y['2026']['ai']} are" not in l:e.append('LIMITS lacks the AI grants of 2026')
import hashlib
for x in (H/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
    d,n=x.split('  ',1)
    if hashlib.sha256((H/n).read_bytes()).hexdigest()!=d:e.append('changed file '+n)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
