"""python3 -IB from_list.py LIST.csv FOLDER   makes the tables of this page from the foundation's own download, or
python3 -IB from_list.py LIST.csv --plant      puts false rows into a copy in memory and shows that each count moves, or does not move."""
import csv,re,sys
def load(p):
    f=open(p,encoding='utf-8-sig',newline='');next(f);return list(csv.DictReader(f))
usd=lambda r:float(r['AMOUNT COMMITTED'] or 0)
# company, does it belong to the large American, European and Japanese makers, how its names begin on the list
MAKERS=[('Pfizer',1,'Pfizer Inc'),('Biological E',0,'BIOLOGICAL E LIMITED'),('Novavax',1,'Novavax'),('Novartis',1,'Novartis Inst|Novartis Pharma|Novartis Vaccines'),('GSK',1,'GlaxoSmithKline'),('LG Chem',0,'LG Chem'),('BioNTech',1,'BioNTech'),('Merck Sharp & Dohme',1,'Merck Sharp & Dohme'),('Dr. Reddy\'s',0,"Dr. Reddy's"),('Bharat Biotech',0,'Bharat Biotech'),('Janssen (Johnson & Johnson)',1,'Janssen'),('Otsuka',1,'Otsuka'),('Cipla',0,'Cipla'),('Serum Institute of India',0,'Serum Institute of India'),('Moderna',1,'ModernaTX'),('Organon',0,'N.V. Organon|Organon International'),('Takeda',1,'Takeda'),('CanSino',0,'CanSino'),('Eli Lilly',1,'Eli Lilly'),('Eubiologics',0,'Eubiologics'),('Aspen Pharma',0,'Aspen Pharma'),('Zydus',0,'Zydus'),('Teva',1,'Teva Pharmaceutical'),('Bayer',1,'Bayer AG'),('SK bioscience',0,'SK bioscience'),('Mylan',0,'Mylan Laboratories'),('Sanofi',1,'Sanofi Aventis Groupe|Sanofi Pasteur'),('CureVac',0,'CureVac'),('Merck KGaA',0,'Merck KGaA')]
AFRICA='Algeria|Angola|Benin|Botswana|Burkina Faso|Burundi|Cabo Verde|Cameroon|Central African Republic|Chad|Comoros|Congo|Djibouti|Egypt|Equatorial Guinea|Eritrea|Eswatini|Ethiopia|Gabon|Gambia|Ghana|Guinea|Guinea-Bissau|Ivoire|Kenya|Lesotho|Liberia|Libya|Madagascar|Malawi|Mali|Mauritania|Mauritius|Morocco|Mozambique|Namibia|Niger|Nigeria|Rwanda|Sao Tome|Senegal|Seychelles|Sierra Leone|Somalia|South Africa|South Sudan|Sudan|Tanzania|Togo|Tunisia|Uganda|Zambia|Zimbabwe'
africa=lambda r:bool(re.search(rf'\b({AFRICA})\b',r['GRANTEE COUNTRY'])) and 'Papua' not in r['GRANTEE COUNTRY']
MINISTRY=re.compile(r"ministr?y.*health|health.*ministry|minist[eè]re de la sant",re.I)
# other public health bodies of Africa: agencies, institutes, regulators, councils, two governments, bodies of several states
OTHER=re.compile(r'primary health ?care (dev|man|board)|nigeria cent(re|er) for disease control|public health (institute|agency)|institute of public health|rwanda biomedical cent|recherche biom[eé]d|instituto nacional de sa|medicines (control|reg|and med|agency)|food and drug|health products reg|pharmacy and poisons|r[eé]gulation pharmaceutique|egyptian drug auth|national agency for the control|aids control|national committee against aids|provincial health div|ghana health service|national health lab|public health lab|medical research (institute|council)|institute of medical research|institute for medical research|malaria control|national drug auth|council for universal health|virus research inst|communicable diseases|nursing and midwifery council|international institute for primary health care|west african health organi[sz]ation|kintampo health|dodowa health|recherche en sciences de la sant|malaria elimination eight|national health research and training|sant[eé] rurale de maf|^kano state government$|^the government of the federal republic of nigeria$',re.I)
def maker(g):
    for n,big,p in MAKERS:
        if re.match(p,g,re.I):return n,big
ministry=lambda r:africa(r) and bool(MINISTRY.search(r['GRANTEE']))
other=lambda r:africa(r) and not ministry(r) and bool(OTHER.search(r['GRANTEE']))
def count(R):
    s=lambda H:[len({r['GRANTEE'] for r in H}),len(H),round(sum(map(usd,H)))];m=[r for r in R if maker(r['GRANTEE'])]
    return [['this page','drug and vaccine companies',*s(m)],['this page','health ministries in Africa',*s([r for r in R if ministry(r)])],
    ['the harshest cut','only the large American, European and Japanese makers',*s([r for r in m if maker(r['GRANTEE'])[1]])],['the harshest cut','health ministries and every other public health body in Africa',*s([r for r in R if ministry(r) or other(r)])]]
if __name__=='__main__':
    R=load(sys.argv[1])
    if sys.argv[2]=='--plant':
        a=count(R);n=0
        for g,c,w in(('Pfizer Inc.','United States',(1,0,1,0)),('BIOLOGICAL E LIMITED','India',(1,0,0,0)),('Ministry of Health, Kenya','Kenya',(0,1,0,1)),('Ministère de la Santé','Togo',(0,1,0,1)),('Ghana Health Service','Ghana',(0,0,0,1)),('Ministry of Health','Viet Nam',(0,0,0,0)),('Pfizer Foundation','United States',(0,0,0,0)),('Ministry of Agriculture','Kenya',(0,0,0,0)),('Ministry of Health','Papua New Guinea',(0,0,0,0))):
            b=count(R+[dict(R[0],GRANTEE=g,**{'GRANTEE COUNTRY':c,'AMOUNT COMMITTED':'1'})]);assert tuple(y[3]-x[3] for x,y in zip(a,b))==w,(g,c);n+=1
        print('planted rows: PASS',n);sys.exit()
    from pathlib import Path
    O=Path(sys.argv[2]);c=lambda x:re.sub(r'\s+',' ',str(x)).strip();W=lambda n,h,X:(O/f'{n}.tsv').write_text('\n'.join('\t'.join(map(c,r)) for r in [h]+X)+'\n',encoding='utf-8')
    S=sorted(R,key=lambda r:(-usd(r),r['GRANT ID']));h=['month','grant_id','usd_committed','grantee','purpose','grantee_country'];row=lambda r:[r['DATE COMMITTED'],r['GRANT ID'],round(usd(r)),r['GRANTEE'],r['PURPOSE'],r['GRANTEE COUNTRY']]
    def group(H,k):
        g={}
        for r in H:g.setdefault(k(r),[]).append(r)
        return sorted(g.items(),key=lambda x:(-sum(map(usd,x[1])),x[0]))
    M=[r for r in S if maker(r['GRANTEE'])];Q=[r for r in S if ministry(r)];B=[r for r in S if other(r)]
    W('both_ways_to_count',['way','side','names','grants','usd_committed'],count(R))
    W('companies',['company','large_american_european_or_japanese','names_on_the_list','grants','usd_committed'],[[k[0],'yes' if k[1] else 'no',' | '.join(sorted({r['GRANTEE'] for r in H})),len(H),round(sum(map(usd,H)))] for k,H in group(M,lambda r:maker(r['GRANTEE']))])
    for n,H in(('health_ministries',Q),('other_public_health_bodies',B)):W(n,['name','country','grants','usd_committed'],[[k[0],k[1],len(X),round(sum(map(usd,X)))] for k,X in group(H,lambda r:(r['GRANTEE'],r['GRANTEE COUNTRY']))])
    W('company_grants',['company']+h,[[maker(r['GRANTEE'])[0]]+row(r) for r in M]);W('ministry_grants',h,[row(r) for r in Q])
    W('two_makers_not_counted',[x for x in h if x!='purpose'],[[y for y,k in zip(row(r),h) if k!='purpose'] for r in S if r['GRANTEE'] in('PT. Bio Farma (Persero)','Inventprise, Inc.')])
    for x in count(R):print(x)
