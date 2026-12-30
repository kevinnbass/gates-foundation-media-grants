"""python3 -I code/make_spec.py out   writes out/SPEC.json; every number comes out of out/tables, none is typed. Then the kit's draw.py draws."""
import csv, json, sys
from pathlib import Path
O = Path(sys.argv[1]); T = lambda n: list(csv.DictReader(open(O / 'tables' / n, encoding='utf-8'), delimiter='\t'))
SHOW = sys.argv[2].split(',') if len(sys.argv) > 2 else None
POINT = {'Vaccines', 'Schools', 'Cows and cattle', 'Toilets'}
w = T('whole_list.tsv')[0]; rows = []
for r in T('subjects.tsv'):
    if SHOW and r['subject'] not in SHOW: continue
    v = int(r['usd_committed']); shown = f'${v / 1e9:.1f} billion' if v >= 1e9 else f'${v / 1e6:.0f} million'
    rows.append({'label': f"{r['subject']}: {int(r['grants']):,} grants", 'shown': shown, 'point': r['subject'] in POINT,
                 'value': {'file': 'tables/grants_by_subject.tsv', 'where': {'subject': r['subject']}, 'column': 'usd_committed', 'do': 'sum'}})
N = {12: 'Twelve', 13: 'Thirteen', 14: 'Fourteen', 11: 'Eleven', 10: 'Ten'}[len(rows)]; total = f"${int(w['usd_committed']) / 1e9:.1f} billion"
S = {'post': 'WE_USED_TO_CALL_THAT_A_GOVERNMENT', 'folder': 'READY_TO_POST__Dec29__shorts/87_WE_USED_TO_CALL_THAT_A_GOVERNMENT',
 'never': ['paid out', 'spent', 'controls', 'bought', 'every need'],
 'from': {'papers/gates-committed-grants-download.csv': 'papers/gates-committed-grants-download.csv'},
 'papers': ['papers/gates-committed-grants-download.csv', 'tables/subjects.tsv', 'tables/whole_list.tsv'],
 'ours': {total: {'is': 'a', 'a': {'file': 'tables/whole_list.tsv', 'where': {'what': 'every grant on the list'}, 'column': 'usd_committed'}, 'why': 'all grants on the list added up'}},
 'pictures': [{'n': 1, 'kind': 'bars',
  'source': {'file': 'tables/grants_by_subject.tsv', 'address': 'https://www.gatesfoundation.org/about/committed-grants/download', 'day': 'December 1, 2026'},
  'top': f"Bill Gates’s foundation has committed {total}, from vaccines to cows",
  'below': f"Committed since {w['first_year']} in grants whose stated purpose names each thing",
  'foot': f"In color: the four in the post. We picked these {N.lower()}; they are not the {N.lower()} largest. A grant that names two of them is counted in full in both bars. Source: Gates Foundation, list of committed grants, updated December 1, 2026.",
  'rows': rows}]}
(O / 'SPEC.json').write_text(json.dumps(S, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(len(rows), 'rows', total)
