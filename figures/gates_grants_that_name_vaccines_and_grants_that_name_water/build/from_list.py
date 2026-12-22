"""python3 -IB from_list.py LIST.csv FOLDER   makes the tables of this page from the foundation's own download, or
python3 -IB from_list.py LIST.csv --plant      puts false rows into a copy in memory and shows that each count moves, or does not move."""
import csv,re,sys
def load(p):
    f=open(p,encoding='utf-8-sig',newline='');next(f);return list(csv.DictReader(f))
usd=lambda r:float(r['AMOUNT COMMITTED'] or 0)
NOT=re.compile(r'waterfronts?|watersheds?|waterless|watery|water-free|super-water-repellent|water[- ]soluble|Underwater Dreams',re.I)   # parks, river basins, dry toilets, an illness, a property of a drug, a film
vaccine=lambda p:bool(re.search('vaccin',p,re.I))
water=lambda p:bool(re.search('water',NOT.sub(' ',p),re.I))
topic=lambda r:'Water, Sanitation and Hygiene' in r['TOPIC'].split('|')
STRICT=re.compile(r'vaccine[- ](preventable|derived|hesitan\w+|escape|seeking|associated|related)|(non|un|under)-?vaccinated|historyofvaccines|vaccinaid',re.I)
WAYS=[('vaccines','"vaccin" in any form, the count of this page',lambda r:vaccine(r['PURPOSE'])),
('vaccines','only "vaccine" and "vaccines"',lambda r:re.search(r'\bvaccines?\b',r['PURPOSE'],re.I)),
('vaccines','without "vaccine-preventable", "vaccine-derived" and the like',lambda r:vaccine(STRICT.sub(' ',r['PURPOSE']))),
('vaccines','with "immunization" as well',lambda r:re.search(r'vaccin|immuni[sz]',r['PURPOSE'],re.I)),
('water','"water" in any form that means water, wastewater too, the count of this page',lambda r:water(r['PURPOSE'])),
('water','only the word "water"',lambda r:re.search(r'\bwater\b',NOT.sub(' ',r['PURPOSE']),re.I)),
('water','every word with "water" in it, waterfront parks too',lambda r:re.search('water',r['PURPOSE'],re.I)),
('water','the topic "Water, Sanitation and Hygiene"',topic),
('water','the topic or the word',lambda r:topic(r) or water(r['PURPOSE']))]
def count(R):
    T=sum(map(usd,R));o=[['all','all grants',len(R),round(T),'100.00']]
    for a,b,f in WAYS:
        H=[r for r in R if f(r)];s=sum(map(usd,H));o.append([a,b,len(H),round(s),f'{100*s/T:.2f}'])
    return o
if __name__=='__main__':
    R=load(sys.argv[1])
    if sys.argv[2]=='--plant':
        a=count(R);n=0;P=dict(R[0],TOPIC='',**{'AMOUNT COMMITTED':'1'})
        for p,k in(('to buy vaccines',1),('to support vaccination in schools',1),('for a Vaccinology course',1),('to bring clean water',5),('to test wastewater',5),('for Water and Sanitation',5)):
            b=count(R+[dict(P,PURPOSE=p)]);assert b[k][2]==a[k][2]+1,p;n+=1
        for p in('to support the Waterfront Park','to develop a waterless toilet','to treat watery diarrhea','to study watershed issues','to buy bed nets'):
            b=count(R+[dict(P,PURPOSE=p)]);assert(b[1][2],b[5][2])==(a[1][2],a[5][2]),p;n+=1
        print('planted rows: PASS',n);sys.exit()
    from pathlib import Path
    O=Path(sys.argv[2]);c=lambda x:re.sub(r'\s+',' ',str(x)).strip();W=lambda n,h,X:(O/f'{n}.tsv').write_text('\n'.join('\t'.join(map(c,r)) for r in [h]+X)+'\n',encoding='utf-8')
    row=lambda r:[r['DATE COMMITTED'],r['GRANT ID'],round(usd(r)),r['GRANTEE'],r['PURPOSE'],r['TOPIC'],r['GRANTEE COUNTRY']];h=['month','grant_id','usd_committed','grantee','purpose','topic','grantee_country'];S=sorted(R,key=lambda r:(-usd(r),r['GRANT ID']))
    W('ways_to_count',['word','what_is_counted','grants','usd_committed','of_every_100_dollars'],count(R))
    W('grants_that_name_vaccines',h,[row(r) for r in S if vaccine(r['PURPOSE'])]);W('grants_that_name_water',h,[row(r) for r in S if water(r['PURPOSE'])])
    W('left_out',h,[row(r) for r in S if re.search('water',r['PURPOSE'],re.I) and not water(r['PURPOSE'])]);W('water_sanitation_and_hygiene_topic',h,[row(r) for r in S if topic(r)])
    for x in count(R):print(x)
    t=[r for r in R if topic(r)];print('topic without the word',sum(not water(r['PURPOSE']) for r in t),round(sum(usd(r) for r in t if not water(r['PURPOSE']))/1e6,1),'both words',sum(vaccine(r['PURPOSE']) and water(r['PURPOSE']) for r in R))
