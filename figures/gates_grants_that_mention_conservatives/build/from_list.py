"""python3 -IB build/from_list.py LIST.csv            counts the words and the names of this page again in the foundation's own download, and compares them with the tables.
python3 -IB build/from_list.py LIST.csv --plant    puts false rows into a copy in memory and shows that the counts move, or do not move."""
import csv,re,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
WORDS=[('conservative, conservatives',r'\bconservatives?\b'),('Republican, Republicans',r'\brepublicans?\b'),('Democrat, Democrats',r'\bdemocrats?\b'),('center-right, right-wing, left-wing',r'\bcent(er|re)-right\b|\b(right|left)-wing\b'),('progressive, progressives',r'\bprogressives?\b'),('liberal, liberals',r'\bliberals?\b'),('bipartisan',r'\bbipartisan\b')]
usd=lambda r:float(r['AMOUNT COMMITTED'] or 0)
def load(p):
    f=open(p,encoding='utf-8-sig',newline='');next(f);return list(csv.DictReader(f))
def words(R):return[(w,len(H),round(sum(map(usd,H)))) for w,p in WORDS for H in[[r for r in R if re.search(p,r['PURPOSE'],re.I)]]]
def names(R,q):H=[r for r in R if q and r['GRANTEE'] in q.split('; ')];return len(H),round(sum(map(usd,H))),max((r['DATE COMMITTED'] for r in H),default='')
if __name__=='__main__':
    R=load(sys.argv[1]);a=words(R);e=[]
    if '--plant' in sys.argv:
        n=0;P=dict(R[0],**{'AMOUNT COMMITTED':'1'})
        for p,i,d in(('to win over Conservatives',0,1),('for the conservation of water',0,0),('conservatively estimated',0,0),('for a Republican club',1,1),('for bipartisan work',6,1)):n+=words(R+[dict(P,PURPOSE=p)])[i][1]-a[i][1]==d
        print('planted rows right',n,'of 5');sys.exit(n!=5)
    if len(R)!=42796:e.append('the list has '+str(len(R))+' grants')
    if [(r['word'],int(r['grants']),int(r['usd_committed'])) for r in L('political_words')]!=a:e.append('political_words.tsv')
    F={r['GRANT ID']:r for r in R};H={r['GRANT ID'] for r in R if re.search(WORDS[0][1],r['PURPOSE'],re.I)};G=L('the_four_grants')
    if H!={g['grant_id'] for g in G} or any((F[g['grant_id']]['GRANTEE'],F[g['grant_id']]['PURPOSE'],F[g['grant_id']]['DATE COMMITTED'],round(usd(F[g['grant_id']])))!=(g['grantee'],g['purpose'],g['month'],int(g['usd_committed_on_the_list'])) for g in G):e.append('the_four_grants.tsv')
    for f in('clients_2026','two_think_tanks'):
        for c in L(f):
            if names(R,c['names_on_the_gates_list'])!=(int(c['gates_grants']),int(c['gates_usd_committed']),c['last_gates_grant']):e.append(f+'.tsv, '+c['names_on_the_gates_list'])
    print('grants',len(R));print('list: PASS' if not e else 'list: DIFFERENT, a later edition of the list or a changed table: '+', '.join(e));sys.exit(bool(e))
