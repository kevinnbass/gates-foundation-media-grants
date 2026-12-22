"""Takes every grant of the division "Global Policy and Advocacy" out of the Gates Foundation's own list.

    python3 build/extract.py --list <committed-grants download, a CSV file> [--write]

The list: https://www.gatesfoundation.org/about/committed-grants/download . Without --write the program compares its result with tables/grants.tsv."""
import argparse,csv,html,re,sys
from pathlib import Path
csv.field_size_limit(10**9)
p=argparse.ArgumentParser();p.add_argument('--list',required=True);p.add_argument('--write',action='store_true');a=p.parse_args();D='Global Policy and Advocacy'
L=open(a.list,encoding='utf-8-sig',errors='replace').read().split('\n');R=list(csv.DictReader(L[next(i for i,l in enumerate(L) if 'GRANTEE' in l and 'AMOUNT' in l):]))
q=lambda s:' '.join(html.unescape(str(s)).split());n=lambda r:int(re.sub(r'\D','',r['AMOUNT COMMITTED']) or 0)
O=[(r['GRANT ID'],r['DATE COMMITTED'],q(r['GRANTEE']),n(r),q(r['PURPOSE']),'this division alone' if r['DIVISION'].strip()==D else 'shared with other divisions',q(r['GRANTEE COUNTRY']),q(r['TOPIC'])) for r in R if D in r['DIVISION'].split('|') or D in r['DIVISION']]
o='grant_id\tcommitted\tgrantee\tusd\tpurpose\tdivision\tcountry\ttopic\n'+''.join('\t'.join(map(str,x))+'\n' for x in sorted(O,key=lambda x:(x[1],x[0])))
f=Path(__file__).resolve().parent.parent/'tables'/'grants.tsv';print('grants on the list',len(R),'| of the division',len(O),'| its own alone',sum(x[5].startswith('this') for x in O))
if a.write:f.write_text(o,encoding='utf-8');sys.exit()
ok=f.read_text(encoding='utf-8')==o;print('extract: PASS' if ok else 'extract: FAIL');sys.exit(not ok)
