"""Rebuilds tables/grants.tsv and tables/tb_alliance_grants.tsv from the Gates Foundation's own list of committed grants.

    python3 build/extract.py --list <committed-grants download, a CSV file> [--out tables]

The list: https://www.gatesfoundation.org/about/committed-grants/download . A grant counts when its grantee is one of the three agencies, a named part of one of them, or the foundation Congress created for it. As a second way of looking, the program lists every grantee whose website is of nih.gov, cdc.gov, fda.gov, fnih.org, cdcfoundation.org or reaganudall.org and is not in the count."""
import argparse,csv,re
from pathlib import Path
csv.field_size_limit(10**9)
p=argparse.ArgumentParser();p.add_argument('--list',required=True);p.add_argument('--out',default=str(Path(__file__).resolve().parent.parent/'tables'));a=p.parse_args()
L=open(a.list,encoding='utf-8-sig',errors='replace').read().split('\n');R=list(csv.DictReader(L[next(i for i,l in enumerate(L) if 'GRANTEE' in l and 'AMOUNT' in l):]))
G=[('NIH','its foundation',r'^Foundation for the National Institutes of Health'),('CDC','its foundation',r'^CDC Foundation'),('FDA','its foundation',r'^Reagan-Udall'),('CDC','the agency',r'^Centers for Disease Control and Prevention'),('FDA','the agency',r'^(US Food and Drug|Center for Biologics Evaluation and Research, FDA)'),('NIH','the agency',r'^(National Institutes of Health|National Institute of Allergy|National Cancer Institute|(Eunice Kennedy Shriver )?National Institute of Child Health|National Institute of Biomedical Imaging|National Heart, Lung|National Library of Medicine|Fogarty International)')]
q=lambda s:' '.join(str(s).split());n=lambda r:int(re.sub(r'\D','',r['AMOUNT COMMITTED']) or 0);out=[];ids=set()
for r in R:
    g=next(((x,k) for x,k,w in G if re.search(w,r['GRANTEE'])),None)
    if g:out.append((*g,r['GRANTEE'],r['DATE COMMITTED'],n(r),r['DURATION (MONTHS)'],r['PURPOSE'],r['GRANT ID']));ids.add(r['GRANT ID'])
H='agency\tto\tgrantee\tcommitted\tusd\tmonths\tpurpose\tgrant_id\n'
open(a.out+'/grants.tsv','w').write(H+''.join('\t'.join(map(q,x))+'\n' for x in sorted(out,key=lambda x:(x[0],x[1],x[3],x[7]))))
T=[(r['GRANTEE'],r['DATE COMMITTED'],n(r),r['DURATION (MONTHS)'],r['PURPOSE'],r['GRANT ID']) for r in R if r['GRANTEE']=='TB Alliance']
open(a.out+'/tb_alliance_grants.tsv','w').write('grantee\tcommitted\tusd\tmonths\tpurpose\tgrant_id\n'+''.join('\t'.join(map(q,x))+'\n' for x in sorted(T,key=lambda x:(x[1],x[5]))))
W=re.compile(r'(?i)//([a-z0-9.-]+\.)?(nih\.gov|cdc\.gov|fda\.gov|cancer\.gov|fnih\.org|cdcfoundation\.org|reaganudall\.org)(/|$)')
o={(r['GRANTEE'],r['GRANTEE WEBSITE']) for r in R if W.search(r['GRANTEE WEBSITE'] or '') and r['GRANT ID'] not in ids}
print('grants in the list',len(R),'| counted',len(out),sum(x[4] for x in out),'| TB Alliance',len(T),sum(x[2] for x in T),'\nwebsite of an agency, not counted:',sorted(o))
