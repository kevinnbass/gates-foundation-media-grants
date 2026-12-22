"""python3 -IB build/from_list.py LIST.csv   finds the grants of this page again in the foundation's own download."""
import csv, re, sys
from pathlib import Path
T = Path(__file__).resolve().parents[1] / 'tables/the_grants.tsv'
f = open(sys.argv[1], encoding='utf-8-sig', newline=''); next(f); R = list(csv.DictReader(f))
CORE = ('OPP48046', 'INV-008166', 'INV-100191')
WHO, NAMED, WIDE = re.compile('university of washington|institute for health metrics', re.I), re.compile('\\bIHME\\b|health metrics and evaluation|burden of disease|\\bGBD\\b', re.I), re.compile('population health metrics|evidence base for (donors|effective)|evidence base to improve population|link those with expenditures', re.I)
def why(r):
    if r['GRANT ID'] in CORE: return 'core grant'
    if NAMED.search(r['PURPOSE'] + ' ' + r['GRANTEE']): return 'names the institute or its study'
    return 'fits, and does not name it' if WIDE.search(r['PURPOSE']) else ''
mine = sorted((r['DATE COMMITTED'], r['GRANT ID'], round(float(r['AMOUNT COMMITTED'] or 0)), why(r), r['PURPOSE'].strip()) for r in R if WHO.search(r['GRANTEE']) and why(r))
page = sorted((g['month'], g['grant_id'], int(g['usd_committed']), g['why_it_is_here'], g['purpose']) for g in csv.DictReader(open(T, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
b = next(csv.DictReader(open(T.parent / 'not_in_any_sum.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)); l = next(r for r in R if r['GRANT ID'] == b['grant_id'])
house = (b['month'], b['grantee'], int(b['usd_committed']), b['purpose']) == (l['DATE COMMITTED'], l['GRANTEE'], round(float(l['AMOUNT COMMITTED'])), l['PURPOSE'].strip())
print(len(R), 'grants on the list,', len(mine), 'of them here')
print('list: PASS' if mine == page and house and len(R) == 42796 else 'list: DIFFERENT, a later edition of the list or a changed table')
sys.exit(mine != page or not house or len(R) != 42796)
