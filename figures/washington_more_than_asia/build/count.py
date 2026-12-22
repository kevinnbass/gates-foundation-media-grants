"""Gates Foundation commitments to grantees in Washington, D.C. and in Asia.
python3 -IB build/count.py --from <grants_committed.tsv>   takes the two sets of grants out of the foundation's whole list and writes every table
python3 -IB build/count.py --check                         recounts every table from tables/washington_grants.tsv and tables/asia_grants.tsv"""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';csv.field_size_limit(10**9)
ASIA='Afghanistan|Bahrain|Bangladesh|Bhutan|Cambodia|China|Cyprus|Hong Kong|India|Indonesia|Israel|Japan|Jordan|Kazakhstan|Korea, Republic of|Kyrgyzstan|Lebanon|Malaysia|Nepal|Pakistan|Palestine, State of|Philippines|Qatar|Saudi Arabia|Singapore|Sri Lanka|Taiwan, Province Of China|Thailand|Türkiye|United Arab Emirates|Viet Nam'.split('|')
MULTI=('International Bank for Reconstruction and Development','International Development Association','International Finance Corporation','International Monetary Fund','Pan American Health Organization','Inter-American Development Bank')
BIG=('United Negro College Fund, Inc.','The GAVI Campaign')
COL=['grant_id','date','year','grantee','city','state','country','region_served','division','topic','amount_usd']
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'));v=lambda r:D(r['amount_usd'] or 0)
def dump(p,R):
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,COL,delimiter='\t',extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(R)
def group(R,k):
    g={}
    for r in R:
        e=g.setdefault(r[k],[0,D(0)]);e[0]+=1;e[1]+=v(r)
    return sorted(g.items(),key=lambda z:(-z[1][1],z[0]))
def make():
    W,A=rd(T/'washington_grants.tsv'),rd(T/'asia_grants.tsv');n,all_=(D(x) for x in (T/'whole_list.tsv').read_text().splitlines()[1].split('\t'))
    w,a=sum(map(v,W)),sum(map(v,A));m=sum(v(r) for r in W if r['grantee'] in MULTI);b=sum(v(r) for r in W if r['grantee'] in BIG)
    cuts=['cut\twashington_usd\tasia_usd\ttimes']+[f'{t}\t{x:.0f}\t{a:.0f}\t{x/a:.2f}' for t,x in(('every grant',w),('Washington without the World Bank group, the IMF, the Inter-American Development Bank and the Pan American Health Organization',w-m),('and without the United Negro College Fund and the GAVI Campaign',w-m-b))]
    names=['grantee\tgrants\tcommitted_usd']+[f'{k}\t{c}\t{s:.0f}' for k,(c,s) in group(W,'grantee')]
    co=['country\tgrants\tcommitted_usd']+[f'{k}\t{c}\t{s:.0f}' for k,(c,s) in group(A,'country')]
    y={};[y.setdefault(r['year'],[D(0),D(0)]).__setitem__(i,y.setdefault(r['year'],[D(0),D(0)])[i]+v(r)) for i,R in((0,W),(1,A)) for r in R]
    yr=['year\twashington_usd\tasia_usd']+[f'{k}\t{p:.0f}\t{q:.0f}' for k,(p,q) in sorted(y.items())]
    su=['what\tvalue',f'grants in the whole list\t{n}',f'whole list, usd\t{all_:.0f}',f'grants to Washington, D.C.\t{len(W)}',f'names in Washington, D.C., as printed\t{len(names)-1}',f'Washington, usd\t{w:.0f}',f'Washington, share of the whole list, pct\t{w/all_*100:.2f}',f'grants to Asia\t{len(A)}',f'countries and territories in Asia\t{len(co)-1}',f'Asia, usd\t{a:.0f}',f'first year\t{min(y)}',f'last year\t{max(y)}',f'years in which Washington is ahead\t{sum(1 for p,q in y.values() if p>q)} of {len(y)}']
    return {'cuts.tsv':cuts,'washington_names.tsv':names,'asia_countries.tsv':co,'by_year.tsv':yr,'summary.tsv':su}
if __name__=='__main__':
    if '--from' in sys.argv:
        R=rd(sys.argv[sys.argv.index('--from')+1]);dump(T/'washington_grants.tsv',[r for r in R if r['state']=='District of Columbia']);dump(T/'asia_grants.tsv',[r for r in R if r['country'] in ASIA]);(T/'whole_list.tsv').write_text(f"grants\tcommitted_usd\n{len(R)}\t{sum(map(v,R)):.0f}\n")
        rs={};[rs.__setitem__(r['region_served'],rs.get(r['region_served'],D(0))+v(r)) for r in R];(T/'region_served.tsv').write_text('region_served\tcommitted_usd\n'+''.join(f'{k}\t{x:.0f}\n' for k,x in sorted(rs.items(),key=lambda z:-z[1])),encoding='utf-8')
    for f,x in make().items():
        t='\n'.join(x)+'\n'
        if '--check' in sys.argv:
            if (T/f).read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+f)
        else:(T/f).write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
