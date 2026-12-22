"""Takes the grants to CNN, NPR and Semafor out of the Gates Foundation's own download and writes tables/grants.tsv.

    python3 -IB build/extract.py gates-committed-grants-download.csv"""
import csv,html,re,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';N={'CNN.com':'CNN','National Public Radio, Inc.':'NPR','Semafor':'Semafor'}
L=open(sys.argv[1],encoding='utf-8-sig',newline='').read().split('\n',1);R=list(csv.DictReader(L[1].splitlines(True)))
near=sorted({r['GRANTEE'] for r in R if re.search(r'(?i)\bcnn\b|cable news network|national public radio|\bnpr\b|semafor',r['GRANTEE'])});assert near==sorted(N),near
S=sorted((r for r in R if r['GRANTEE'] in N),key=lambda r:(list(N).index(r['GRANTEE']),r['DATE COMMITTED']))
h=['newsroom','grantee_as_printed','grant_id','date_committed','months','amount_usd','purpose_as_printed','division','region_served','topic'];c=lambda s:html.unescape(re.sub(r'\s+',' ',s)).strip()
(T/'grants.tsv').write_text('\t'.join(h)+'\n'+''.join('\t'.join([N[r['GRANTEE']],r['GRANTEE'],r['GRANT ID'],r['DATE COMMITTED'],r['DURATION (MONTHS)'],re.sub(r'\D','',r['AMOUNT COMMITTED']),c(r['PURPOSE']),r['DIVISION'],r['REGION SERVED'],r['TOPIC']])+'\n' for r in S),encoding='utf-8')
print(L[0].strip(),'|',len(R),'grants read,',len(S),'written')
