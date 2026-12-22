"""Adds up tables/grants.tsv and writes tables/newsrooms.tsv, or compares it with --check."""
import csv,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';G=list(csv.DictReader(open(T/'grants.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));o=['newsroom\tgrants\tcommitted_usd\tfirst\tlast']
for n in('NPR','Semafor','CNN'):
    g=[r for r in G if r['newsroom']==n];o.append(f"{n}\t{len(g)}\t{sum(int(r['amount_usd']) for r in g)}\t{min(r['date_committed'] for r in g)}\t{max(r['date_committed'] for r in g)}")
t='\n'.join(o)+'\n'
if '--check' in sys.argv:
    ok=(T/'newsrooms.tsv').read_text(encoding='utf-8')==t and len({r['grant_id'] for r in G})==len(G);print('count: PASS' if ok else 'count: FAIL');sys.exit(not ok)
(T/'newsrooms.tsv').write_text(t,encoding='utf-8');print(t)
