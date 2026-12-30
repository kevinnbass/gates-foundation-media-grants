"""python3 -I code/make_elements.py out ELEMENTS.tsv   one row a mark: what stands on the picture / the paper's exact words / address / saved file / place"""
import csv, json, sys
from pathlib import Path
O = Path(sys.argv[1]); P = json.loads((O / 'SPEC.json').read_text())['pictures'][0]; A = P['source']['address']; F = 'papers/gates-committed-grants-download.csv'
T = lambda n: list(csv.DictReader(open(O / 'tables' / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)); G, S, w = T('grants_by_subject.tsv'), {r['subject']: r for r in T('subjects.tsv')}, T('whole_list.tsv')[0]
X = [['on_the_picture', 'the_papers_exact_words', 'address', 'saved_file', 'place'],
 [P['top'], f"no sentence of the paper: our sum of column AMOUNT COMMITTED over all {w['grants']} rows = {w['usd_committed']}", A, F, 'every row; tables/whole_list.tsv'],
 [P['below'], f"columns PURPOSE, DATE COMMITTED and AMOUNT COMMITTED; the first date is in {w['first_year']}", A, F, 'head line and column DATE COMMITTED'],
 ['updated December 1, 2026', w['line_on_top_of_the_list'], A, F, 'line 1'],
 ['In color: the four in the post', 'Schools. Vaccines. Toilets. Cows.', '', '1_TEXT__post_this.txt', 'line 1'],
 ['We picked these twelve; they are not the twelve largest', f"tuberculosis, not drawn: {S['Tuberculosis']['grants']} grants, {S['Tuberculosis']['usd_committed']}", A, 'tables/subjects.tsv', 'row Tuberculosis'],
 ['A grant that names two of them is counted in full in both bars', 'our rule of counting', '', 'code/make_tables.py', 'RULES']]
for r in P['rows']:
    n = r['label'].split(':')[0]; s = S[n]; g = max((g for g in G if g['subject'] == n), key=lambda g: int(g['usd_committed']))
    X.append([f"{r['label']} | {r['shown']} | bar", f"sum {s['usd_committed']} over {s['grants']} grants whose PURPOSE has {s['rule']}; the largest, {g['usd_committed']} to {g['grantee']}: \"{g['purpose']}\"", A, F, f"rows in tables/grants_by_subject.tsv, subject {n}; the quoted one: GRANT ID {g['grant_id']}"])
Path(sys.argv[2]).write_text('\n'.join('\t'.join(r) for r in X) + '\n', encoding='utf-8'); print(len(X) - 1, 'rows')
