"""The facts the figure prints, derived from the tables in input/tables/ (written by derive.py from data/committed/).
derive() is used by derive.py and reproduce_figure.py (to bind every fact the record cites)."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / 'input' / 'tables'
NAMES = ('grant_spans.tsv', 'running_by_year.tsv', 'org_timeline.tsv', 'first_grant_by_year.tsv')
csv.field_size_limit(10**9)


def load(folder=TABLES):
    out = {}
    for n in NAMES:
        with open(Path(folder) / n, encoding='utf-8', newline='') as fh:
            out[n] = list(csv.DictReader(fh, delimiter='\t'))
    return out


def derive(T):
    gs, _, ot, fg = (T[n] for n in NAMES)   # running_by_year.tsv feeds no fact of this figure
    D = {}
    D['organisations'] = len(ot)
    by_year = {}
    for r in fg:                                                            # in the table's order: largest total first in a year
        by_year.setdefault(r['first_grant_year'], []).append([r['organisation'], r['class']])
    D['first_by_year'] = by_year
    D['first_years'] = sorted(by_year)
    count = lambda lo, hi: sum(len(v) for y, v in by_year.items() if lo <= int(y) <= hi)
    D['n_first_before_2016'] = count(1900, 2015)
    D['n_first_2016_on'] = count(2016, 9999)
    D['n_first_2020_on'] = count(2020, 9999)
    D['n_first_2025_26'] = count(2025, 2026)
    D['first_2025_26'] = [x[0] for y in ('2025', '2026') for x in by_year.get(y, [])]
    D['most_new_in_a_year'] = max(len(v) for v in by_year.values())
    D['years_with_most_new'] = [y for y in sorted(by_year) if len(by_year[y]) == D['most_new_in_a_year']]
    D['latest_grant_month'] = max(r['first_month'] for r in gs)
    # facts the sentences of claims.tsv state, from the same tables (fact_rows lists them: CLAIM_KEYS)
    C = {}
    new = lambda lo, hi: [r for r in fg if lo <= int(r['first_grant_year']) <= hi]
    C['news_outlets_first_2016_on'] = sum(1 for r in new(2016, 9999) if r['class'] == 'News outlet')
    C['news_outlets_first_before_2016'] = sum(1 for r in new(1900, 2015) if r['class'] == 'News outlet')
    C['first_2025_26_by_class'] = {k: sum(1 for r in new(2025, 2026) if r['class'] == k) for k in ('News outlet', 'Journalism organisation', 'Other media producer')}
    top = sorted(new(2025, 2026), key=lambda r: -int(r['usd_committed_in_all']))[0]
    C['largest_first_2025_26'] = [top['organisation'], int(top['usd_committed_in_all']), int(top['grants_in_all'])]
    C['one_grant_only_first_2016_on'] = sum(1 for r in new(2016, 9999) if int(r['grants_in_all']) == 1)
    u16, uall = sum(int(r['usd_committed_in_all']) for r in new(2016, 9999)), sum(int(r['usd_committed_in_all']) for r in fg)
    C['usd_first_2016_on'], C['usd_all'] = u16, uall
    C['pct_usd_first_2016_on'] = round(100 * u16 / uall, 1)
    C['every_year_has_a_new_name'] = [int(min(by_year)), int(max(by_year)), all(str(y) in by_year for y in range(int(min(by_year)), int(max(by_year)) + 1))]
    D['claims'] = C
    return D


def get(D, path):
    """path like 'first_by_year/2025' or 'first_by_year/2025/0'."""
    cur = D
    for p in path.split('/'):
        cur = cur[int(p)] if isinstance(cur, list) else cur[p]
    return cur


HOW = {
    'organisations': 'input/tables/org_timeline.tsv: number of rows (one per media organisation)',
    'first_by_year': 'input/tables/first_grant_by_year.tsv: organisations (name, class) by the year of their first grant, in the table order',
    'first_years': 'input/tables/first_grant_by_year.tsv: the years with a first grant',
    'n_first_before_2016': 'input/tables/first_grant_by_year.tsv: rows with first_grant_year before 2016',
    'n_first_2016_on': 'input/tables/first_grant_by_year.tsv: rows with first_grant_year 2016 or later',
    'n_first_2020_on': 'input/tables/first_grant_by_year.tsv: rows with first_grant_year 2020 or later',
    'n_first_2025_26': 'input/tables/first_grant_by_year.tsv: rows with first_grant_year 2025 or 2026',
    'first_2025_26': 'the same rows: organisations',
    'most_new_in_a_year': 'input/tables/first_grant_by_year.tsv: the largest number of rows of one year',
    'years_with_most_new': 'the years with that number',
    'latest_grant_month': 'input/tables/grant_spans.tsv: the latest first_month',
    'claims': None,                        # CLAIMS_HOW
}
KEYS = {'joined': ('organisations', 'first_by_year', 'first_years', 'n_first_before_2016', 'n_first_2016_on', 'n_first_2020_on', 'n_first_2025_26',
                   'first_2025_26', 'most_new_in_a_year', 'years_with_most_new', 'latest_grant_month', 'claims')}

CLAIM_KEYS = {'joined': ('news_outlets_first_2016_on', 'news_outlets_first_before_2016', 'first_2025_26_by_class', 'largest_first_2025_26',
                         'one_grant_only_first_2016_on', 'usd_first_2016_on', 'usd_all', 'pct_usd_first_2016_on', 'every_year_has_a_new_name')}
CLAIMS_HOW = {'joined': 'a fact a sentence of claims.tsv states, from the same tables (see figfacts.derive): from first_grant_by_year.tsv (class, usd_committed_in_all, grants_in_all)'}


def fact_rows(D, figure):
    """One row per leaf of the facts this figure uses: key (a path as record.tsv's fields cite it), value, how."""
    out = []

    def walk(path, x, how):
        if isinstance(x, dict):
            for k in x:
                walk(f'{path}/{k}', x[k], how)
        elif isinstance(x, list) and x and isinstance(x[0], (list, dict)):
            for i, y in enumerate(x):
                walk(f'{path}/{i}', y, how)
        else:
            out.append([path, json.dumps(x, ensure_ascii=False) if isinstance(x, list) else x, how])
    for k in KEYS[figure]:
        if k == 'claims':
            walk(k, {c: D[k][c] for c in CLAIM_KEYS[figure]}, CLAIMS_HOW[figure])
        else:
            walk(k, D[k], HOW[k])
    return out
