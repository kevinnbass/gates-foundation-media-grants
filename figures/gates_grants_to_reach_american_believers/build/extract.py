"""Looks through the Gates Foundation's own list for every grant with a word of faith in its purpose, and checks that each one was read (tables/all_229_readings.tsv) and stands there as the list has it.

    python3 -IB build/extract.py --list <committed-grants download, a CSV file>

The list: https://www.gatesfoundation.org/about/committed-grants/download . The other rows of the table have a religious word only in the name of the group. By the rule none of those can count, they were mixed in on purpose."""
import argparse,csv,html,re,sys
from pathlib import Path
csv.field_size_limit(10**9);T=Path(__file__).resolve().parent.parent/'tables'
WORDS=re.compile(r"(?i)\bfaith|church|christian|evangel|catholic|mormon|latter-day|congregation|religio|\bpastors?\b|clergy|\bpope\b|vatican|muslim|islam|jewish|rabbi|\bimam|theolog|spiritual|interfaith|values.(based|aligned)|parish|diocese|gospel")
p=argparse.ArgumentParser();p.add_argument('--list',required=True);a=p.parse_args()
L=open(a.list,encoding='utf-8-sig',errors='replace').read().split('\n');R=list(csv.DictReader(L[next(i for i,l in enumerate(L) if 'GRANTEE' in l and 'AMOUNT' in l):]))
q=lambda s:' '.join(html.unescape(str(s)).split());row=lambda r:(r['DATE COMMITTED'],q(r['GRANTEE']),str(int(re.sub(r'\D','',r['AMOUNT COMMITTED']) or 0)),q(r['PURPOSE']))
A={r['GRANT ID']:row(r) for r in R};F={i for i,r in A.items() if WORDS.search(r[3])};W={r['grant_id']:r for r in csv.DictReader(open(T/'all_229_readings.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)}
e=[f'not read: {i}' for i in sorted(F-set(W))]+[f'not as on the list: {i}' for i,r in W.items() if A.get(i)!=(r['committed'],r['grantee'],r['usd'],r['purpose'])]+[f'word of faith: {i}' for i,r in W.items() if (i in F)!=(r['word_of_faith_in_the_purpose']=='yes')]
print('grants on the list',len(R),'| with a word of faith in the purpose',len(F),'| read',len(W));print('extract: PASS' if not e else 'extract: FAIL '+'; '.join(e[:20]));sys.exit(bool(e))
