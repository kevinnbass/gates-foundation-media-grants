"""The names on the Gates Foundation's K-12 money. Reads tables/GRANTS.tsv (or the whole list, data/committed/grants_committed.tsv of kevinnbass/gates-foundation-media-grants, if its path is given), writes tables/GRANTEES.tsv and tables/TOTALS.tsv, or compares with --check.
A grant counts when "K-12 Education" is one of the topics that the foundation prints for it. A name counts as the list prints it. Column joined_name joins spellings that differ only in case, punctuation or a closing Inc., LLC and the like."""
import csv,re,sys
from collections import defaultdict
from pathlib import Path as P
H=P(__file__).resolve().parent.parent;a=[x for x in sys.argv[1:] if not x.startswith('--')];SRC=P(a[0]) if a else H/'tables/GRANTS.tsv'
R=[r for r in csv.DictReader(open(SRC,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE) if 'K-12 Education' in r['topic'].split('|')]
usd=lambda r:int(float(r['amount_usd'] or 0));J=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'(,? (inc|llc|ltd|corp|corporation|incorporated|pbc|co)\.?)$','',re.sub(r'^the ','',s.strip().lower())))
G=defaultdict(list);[G[r['grantee']].append(r) for r in R]
rows=sorted(((sum(map(usd,q)),len(q),k,q) for k,q in G.items()),key=lambda x:(-x[0],x[2]))
A='place\tgrantee\tgrants\tcommitted_usd\tfirst\tlast\tcity\tstate\tcountry\tjoined_name\n'+''.join('\t'.join(map(str,(i,k,n,v,min(r['date'] for r in q),max(r['date'] for r in q),q[0]['city'],q[0]['state'],q[0]['country'],J(k))))+'\n' for i,(v,n,k,q) in enumerate(rows,1))
only=[r for r in R if r['topic']=='K-12 Education'];us={r['grantee'] for r in R if r['country']=='United States'}
B='measure\tvalue\n'+''.join(f'{k}\t{v}\n' for k,v in (('grants',len(R)),('committed_usd',sum(map(usd,R))),('names_as_printed',len(G)),('names_after_joining_spellings',len({J(k) for k in G})),('names_in_the_united_states',len(us)),('first_month',min(r['date'] for r in R)),('last_month',max(r['date'] for r in R)),('grants_with_k12_as_the_only_topic',len(only)),('committed_usd_with_k12_as_the_only_topic',sum(map(usd,only))),('names_with_k12_as_the_only_topic',len({r['grantee'] for r in only}))))
for n,t in(('GRANTEES.tsv',A),('TOTALS.tsv',B)):
    p=H/'tables'/n
    if '--check' in sys.argv:
        if p.read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+n)
    else:p.write_text(t,encoding='utf-8')
print('count: PASS' if '--check' in sys.argv else 'tables written')
