"""python3 -IB build/from_list.py LIST.csv FOLDER   makes the tables of this page from the foundation's own download, or
python3 -IB build/from_list.py LIST.csv --plant      puts false rows into a copy in memory and shows that each count moves."""
import csv,re,sys,unicodedata
from pathlib import Path
H=Path(__file__).resolve().parent
def load(p):
    with open(p,encoding='utf-8-sig',newline='') as f:
        next(f);return list(csv.DictReader(f))
def tok(s):return re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s))
# AI: the rule of the page gates_grants_that_say_black_and_grants_that_say_ai, word for word, with one more grant left out, because this page begins in 2015 and that one in 2019
OTHER={'INV-009917':'AI is artificial insemination, of dairy cattle','INV-003422':'AI is active ingredient, in insecticides','INV-017131':'AI is active ingredient, on bed nets','INV-088987':'AI is artificial insemination, of dairy cows'}   # found by reading every row
def ai(p):
    t=tok(p);l=[x.lower() for x in t];return 'AI' in t or any(l[k:k+2]==['artificial','intelligence'] for k in range(len(l)))
# climate: every purpose with climat- in it, less these, found by reading every row
NOT_CLIMATE={'INV-008057':'the climate control of a museum building','OPP1129024':'storage of a medicine in hot climates','INV-002592':'the climate of a school','INV-005125':'agro-climatic zones, a map of farming regions, in a food atlas','INV-005090':'agro-climatic zones, a map of farming regions, in a food database','INV-030098':'the climate of a campus','INV-030985':'the climate of a campus','INV-030092':'the racial climate of a campus','INV-031162':'the climate of a campus','INV-042550':'storage of a medicine in warm climates','INV-043372':'the climate of a school','INV-054035':'the climate of a campus'}
def climate(p):return 'climat' in p.lower()
WIDE=re.compile(r'(?i)\b(global warming|green-?house|emissions?|carbon)\b')
NOT_WIDE={'INV-031381':'carbon nanofibers in a sanitary pad','INV-061183':'carbon as raw material for food','INV-064006':'carbon as raw material for food','INV-095758':'carbon as raw material for food','INV-095118':'carbon as raw material for food','INV-108782':'carbon as raw material for food'}
def wide(p):return bool(WIDE.search(re.sub(r'(?i)positron emission','',p)))
usd=lambda r:float(r['AMOUNT COMMITTED'] or 0)
isc=lambda r:climate(r['PURPOSE']) and r['GRANT ID'] not in NOT_CLIMATE
isa=lambda r:ai(r['PURPOSE']) and r['GRANT ID'] not in OTHER
isw=lambda r:isc(r) or(wide(r['PURPOSE']) and r['GRANT ID'] not in NOT_WIDE)
def count(R):
    Y=[]
    for y in range(2015,2027):
        a=[r for r in R if r['DATE COMMITTED'][:4]==str(y)];row=[y,len(a)]
        for f in(isc,isa,isw,lambda r:isc(r) and isa(r)):
            b=[r for r in a if f(r)];row+=[len(b),round(sum(map(usd,b)))]
        Y.append(row)
    return Y
GROUPS={'H':'health and medicine','F':'farming and weather','S':'schools and colleges','M':'benefits, jobs, law and money','G':'national AI centers, rules, and several fields at once','C':'tools for givers and nonprofits'}
if __name__=='__main__':
    R=load(sys.argv[1])
    if sys.argv[2]=='--plant':
        a=count(R)[-1];n=0
        for p,want in(('to help farmers adapt to climate change',(1,0,1,0)),('to grow Climate-smart rice',(1,0,1,0)),('to cut greenhouse gas emissions',(0,0,1,0)),('to test an AI tutor',(0,1,0,0)),('to test an artificial-intelligence tutor',(0,1,0,0)),('to use AI against climate change',(1,1,1,1)),('to induce remission of HIV',(0,0,0,0)),('positron emission tomography',(0,0,0,0)),('to train aid workers',(0,0,0,0))):
            b=count(R+[dict(R[0],PURPOSE=p,**{'GRANT ID':'PLANT','DATE COMMITTED':'2026-12','AMOUNT COMMITTED':'1'})])[-1]
            assert tuple(b[k]-a[k] for k in(2,4,6,8))==want and tuple(b[k]-a[k] for k in(3,5,7,9))==want,p;n+=1
        print('planted rows: PASS',n);sys.exit()
    O=Path(sys.argv[2]);clean=lambda c:re.sub(r'\s+',' ',str(c)).strip()
    W=lambda n,h,X:(O/f'{n}.tsv').write_text('\n'.join('\t'.join(map(clean,r)) for r in [h]+X)+'\n',encoding='utf-8')
    row=lambda r:[r['DATE COMMITTED'],r['GRANT ID'],round(usd(r)),r['GRANTEE'],r['PURPOSE'],r['DIVISION'],r['GRANTEE COUNTRY']];h=['month','grant_id','usd_committed','grantee','purpose','division','grantee_country']
    I=[r for r in sorted(R,key=lambda r:(r['DATE COMMITTED'],r['GRANT ID'])) if '2015'<=r['DATE COMMITTED'][:4]<='2026']
    with open(H/'group_of_grant.tsv',encoding='utf-8') as f:g=dict(x.rstrip('\n').split('\t') for x in list(f)[1:])
    late=[r for r in I if isa(r) and r['DATE COMMITTED']>='2024'];assert {r['GRANT ID'] for r in late}==set(g),'the groups do not fit the list'
    W('by_year',['year','all_grants','climate','climate_usd','ai','ai_usd','climate_wider_rule','climate_wider_rule_usd','both','both_usd'],count(R))
    W('grants_that_name_climate',h,[row(r) for r in I if isc(r)])
    W('grants_that_name_ai',h+['group_2024_to_2026'],[row(r)+[GROUPS[g[r['GRANT ID']]] if r['GRANT ID'] in g else ''] for r in I if isa(r)])
    W('grants_that_name_both',h,[row(r) for r in I if isc(r) and isa(r)])
    W('added_by_the_wider_rule',h,[row(r) for r in I if isw(r) and not isc(r)])
    W('left_out',h+['left_out_of','why'],[row(r)+[k,d[r['GRANT ID']]] for k,d,f in(('climate',NOT_CLIMATE,climate),('AI',OTHER,ai),('the wider rule',NOT_WIDE,wide)) for r in I if f(r['PURPOSE']) and r['GRANT ID'] in d])
    T=[]
    for k,name in GROUPS.items():
        q=[r for r in late if g[r['GRANT ID']]==k];T.append([name]+[f(z) for y in('2024','2025','2026','') for z in[[r for r in q if r['DATE COMMITTED'].startswith(y)]] for f in(len,lambda z:round(sum(map(usd,z))))])
    W('ai_groups',['group','grants_2024','usd_2024','grants_2025','usd_2025','grants_2026','usd_2026','grants','usd'],T)
    for r in count(R):print(*r)
    for r in T:print(*r)
