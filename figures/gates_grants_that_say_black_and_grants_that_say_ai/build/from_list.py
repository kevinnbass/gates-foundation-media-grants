"""python3 -IB from_list.py LIST.csv FOLDER   makes the tables of this page from the foundation's own download, or
python3 -IB from_list.py LIST.csv --plant      puts false rows into a copy in memory and shows that each count moves."""
import csv,re,sys,unicodedata
from collections import defaultdict
def load(p):
    f=open(p,encoding='utf-8-sig',newline='');next(f);return list(csv.DictReader(f))
def tok(s):return re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s))
NOT={'soldier','fly','flies','sigatoka'}   # insects and a crop disease
def black(p):
    l=[x.lower() for x in tok(p)];i=[k for k,x in enumerate(l) if x in('black','blacks')]
    return 'no' if not i else 'left out' if all((l+[''])[k+1] in NOT for k in i) else 'yes'
OTHER={'INV-003422':'AI is active ingredient, in insecticides','INV-017131':'AI is active ingredient, on bed nets','INV-088987':'AI is artificial insemination, of dairy cows'}   # found by reading every row
def ai(p):
    t=tok(p);l=[x.lower() for x in t];return 'AI' in t or any(l[k:k+2]==['artificial','intelligence'] for k in range(len(l)))
usd=lambda r:float(r['AMOUNT COMMITTED'] or 0);sent=lambda H:len({re.sub(r'\s+',' ',r['PURPOSE']).strip().lower() for r in H})
def count(R):
    Y=[]
    for y in range(2019,2027):
        a=[r for r in R if r['DATE COMMITTED'][:4]==str(y)];b=[r for r in a if black(r['PURPOSE'])=='yes'];c=[r for r in a if ai(r['PURPOSE']) and r['GRANT ID'] not in OTHER]
        Y.append([y,len(a),len(b),sent(b),round(sum(map(usd,b))),len(c),sent(c),round(sum(map(usd,c)))])
    return Y
GR=re.compile(r'(?i)\bblack\b|negro|african american|morehouse|howard university')
if __name__=='__main__':
    R=load(sys.argv[1])
    if sys.argv[2]=='--plant':
        a=count(R);n=0
        for p,k in(('to support Black students',2),('to support black teachers',2),('to test AI in schools',5),('to test an artificial-intelligence tutor',5),('to test Artificial Intelligence',5)):
            b=count(R+[dict(R[0],PURPOSE=p,**{'GRANT ID':'PLANT','DATE COMMITTED':'2026-12','AMOUNT COMMITTED':'1'})]);assert b[-1][k]==a[-1][k]+1,p;n+=1
        for p in('to study black soldier fly larvae','to train aid workers','to repair the chair'):
            b=count(R+[dict(R[0],PURPOSE=p,**{'DATE COMMITTED':'2026-12','AMOUNT COMMITTED':'1'})]);assert (b[-1][2],b[-1][5])==(a[-1][2],a[-1][5]),p;n+=1
        print('planted rows: PASS',n);sys.exit()
    from pathlib import Path
    O=Path(sys.argv[2]);W=lambda n,h,X:(O/f'{n}.tsv').write_text('\n'.join('\t'.join(re.sub(r'\s+',' ',str(c)).strip() for c in r) for r in [h]+X)+'\n',encoding='utf-8')
    row=lambda r:[r['DATE COMMITTED'],r['GRANT ID'],round(usd(r)),r['GRANTEE'],r['PURPOSE'],r['DIVISION'],r['GRANTEE COUNTRY']];h=['month','grant_id','usd_committed','grantee','purpose','division','grantee_country'];K=lambda r:(r['DATE COMMITTED'],r['GRANT ID'])
    W('by_year',['year','all_grants','black','black_different_sentences','black_usd','ai','ai_different_sentences','ai_usd'],count(R))
    I=[r for r in sorted(R,key=K) if '2019'<=r['DATE COMMITTED'][:4]<='2026']
    W('grants_that_say_black',h,[row(r) for r in I if black(r['PURPOSE'])=='yes']);W('left_out',h+['why'],[row(r)+['an insect'] for r in I if black(r['PURPOSE'])=='left out']+[row(r)+[OTHER[r['GRANT ID']]] for r in I if r['GRANT ID'] in OTHER]);W('grants_that_say_ai',h,[row(r) for r in I if ai(r['PURPOSE']) and r['GRANT ID'] not in OTHER])
    N=[r for r in I if r['DATE COMMITTED']>='2025-02'];W('groups_since_february_2025',h,[row(r) for r in N if GR.search(r['GRANTEE'])])
    X=[('Black',lambda p:black(p)=='yes'),('African American',lambda p:re.search(r'(?i)african[- ]american',p)),('of color',lambda p:re.search(r'(?i)\bof colou?r\b',p)),('race, racial, racism',lambda p:re.search(r'(?i)\braces?\b|\bracial|\bracis',p)),('HBCU',lambda p:re.search(r'\bHBCUs?\b',p)),('Latino, Latinx, Hispanic',lambda p:re.search(r'(?i)\blatin(o|a|x|e)s?\b|hispanic',p))]
    W('words_about_race',['word','grants_2021','grants_since_february_2025'],[[k,sum(bool(f(r['PURPOSE'])) for r in I if r['DATE COMMITTED'][:4]=='2021'),sum(bool(f(r['PURPOSE'])) for r in N)] for k,f in X])
    print(len(R),'grants',len(N),'since February 2025',count(R))
