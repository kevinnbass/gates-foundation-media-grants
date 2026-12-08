"""The facts the figure prints, derived from three of the four tables in input/tables/ (written by derive.py from data/committed/;
first_grant_by_year.tsv is recounted and compared only).
derive() is used by build.py (to place the bars) and by derive.py and reproduce_figure.py (to bind every number the record states)."""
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


def straight(s):
    """Straight quotation marks only; the tables print two names with a curly apostrophe."""
    return s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')


def display(name):
    return straight(name)


def mi(ymstr):
    return int(ymstr[:4]) * 12 + int(ymstr[5:7]) - 1


def derive(T):
    gs, ry, ot = (T[n] for n in NAMES[:3])
    D = {}
    D['organisations'] = len(ot)
    D['grants'] = len(gs)
    D['running'] = {r['year']: int(r['organisations_with_a_running_grant']) for r in ry}
    D['running_news'] = {r['year']: int(r['news_outlets']) for r in ry}
    top = max(int(r['organisations_with_a_running_grant']) for r in ry)
    peaks = [r['year'] for r in ry if int(r['organisations_with_a_running_grant']) == top]
    D['peak_year'], D['peak_orgs'], D['peak_unique'] = peaks[0], top, len(peaks) == 1
    D['peak_news'] = D['running_news'][D['peak_year']]
    D['lowest_2016_2026'] = min(D['running'][str(y)] for y in range(2016, 2027))
    D['last_month_any'] = max(r['last_month'] for r in gs)
    D['class_of'] = {r['organisation']: r['class'] for r in ot}
    D['into27'] = [r['organisation'] for r in ot if r['last_listed_month'] >= '2027-01']
    D['n_into27'] = len(D['into27'])
    D['long_rows'] = [[r['organisation'], r['class'], int(r['years_with_a_grant_running']), r['last_listed_month']]
                      for r in ot if int(r['years_with_a_grant_running']) >= 10]          # in the table's order: longest first
    D['n_long'] = len(D['long_rows'])
    D['n_long_into27'] = sum(1 for x in D['long_rows'] if x[3] >= '2027-01')
    rest = [r for r in ot if int(r['years_with_a_grant_running']) < 10]
    D['n_rest'] = len(rest)
    key = lambda n: display(n).casefold()
    D['rest_into27'] = sorted((r['organisation'] for r in rest if r['last_listed_month'] >= '2027-01'), key=key)   # A to Z
    D['rest_other'] = sorted((r['organisation'] for r in rest if r['last_listed_month'] < '2027-01'), key=key)
    D['n_rest_into27'], D['n_rest_other'] = len(D['rest_into27']), len(D['rest_other'])
    spans = {}
    for r in gs:
        spans.setdefault(r['organisation'], []).append([r['grant_id'], r['first_month'], r['last_month']])
    D['spans'] = {o: sorted(v, key=lambda x: (x[1], x[2], x[0])) for o, v in spans.items()}
    D['n_grants_drawn'] = sum(len(D['spans'][x[0]]) for x in D['long_rows'])
    D['n_grants_drawn_into27'] = sum(1 for x in D['long_rows'] for s in D['spans'][x[0]] if s[2] >= '2027-01')
    D['nyears'] = {r['organisation']: int(r['years_with_a_grant_running']) for r in ot}
    # facts the sentences of claims.tsv state, from the same tables
    C = {}
    npr = sorted(D['spans'].get('NPR', []), key=lambda s: (s[1], s[0]))
    if npr:
        C['npr_first_month'] = npr[0][1]
        C['npr_latest_dated_grant'] = max(npr, key=lambda s: (s[1], s[0]))
        C['npr_calendar_years_with_a_grant_running'] = D['nyears']['NPR']
        C['npr_first_to_last_year'] = [int(npr[0][1][:4]), max(int(s[2][:4]) for s in npr)]
    D['claims'] = C
    return D


def get(D, path):
    """path like 'running/2025' or 'long_rows/0/2'."""
    cur = D
    for p in path.split('/'):
        cur = cur[int(p)] if isinstance(cur, list) else cur[p]
    return cur


HOW = {
    'organisations': 'input/tables/org_timeline.tsv: number of rows (one per media organisation)',
    'grants': 'input/tables/grant_spans.tsv: number of rows (one per media grant)',
    'running': 'input/tables/running_by_year.tsv: column organisations_with_a_running_grant, by year (a grant runs from the month of its date for its listed duration)',
    'running_news': 'input/tables/running_by_year.tsv: column news_outlets, by year',
    'peak_year': 'input/tables/running_by_year.tsv: the year with the largest organisations_with_a_running_grant',
    'peak_orgs': 'input/tables/running_by_year.tsv: the largest organisations_with_a_running_grant',
    'peak_unique': 'input/tables/running_by_year.tsv: whether one year alone has the largest count',
    'peak_news': 'input/tables/running_by_year.tsv: news_outlets in the peak year',
    'lowest_2016_2026': 'input/tables/running_by_year.tsv: the smallest organisations_with_a_running_grant of 2016 to 2026',
    'last_month_any': 'input/tables/grant_spans.tsv: the latest last_month',
    'into27': 'input/tables/org_timeline.tsv: organisations with last_listed_month 2027-01 or later',
    'n_into27': 'input/tables/org_timeline.tsv: rows with last_listed_month 2027-01 or later',
    'long_rows': 'input/tables/org_timeline.tsv: rows with years_with_a_grant_running 10 or more, in the table order (organisation, class, years, last listed month)',
    'n_long': 'input/tables/org_timeline.tsv: rows with years_with_a_grant_running 10 or more',
    'n_long_into27': 'the same rows with last_listed_month 2027-01 or later',
    'n_rest': 'input/tables/org_timeline.tsv: rows with years_with_a_grant_running under 10',
    'rest_into27': 'the same rows with last_listed_month 2027-01 or later, A to Z',
    'rest_other': 'the same rows with last_listed_month before 2027-01, A to Z',
    'n_rest_into27': 'count of rest_into27',
    'n_rest_other': 'count of rest_other',
    'spans': 'input/tables/grant_spans.tsv: each organisation\'s grants (grant_id, first_month, last_month)',
    'n_grants_drawn': 'input/tables/grant_spans.tsv: grants of the organisations in long_rows',
    'n_grants_drawn_into27': 'the same grants with last_month 2027-01 or later',
    'class_of': 'input/tables/org_timeline.tsv: column class',
    'nyears': 'input/tables/org_timeline.tsv: column years_with_a_grant_running',
    'claims': None,                        # per figure: CLAIMS_HOW
}
KEYS = {'running': ('organisations', 'grants', 'running', 'running_news', 'peak_year', 'peak_orgs', 'peak_unique', 'peak_news', 'lowest_2016_2026', 'last_month_any',
                    'n_into27', 'long_rows', 'n_long', 'n_long_into27', 'n_rest', 'rest_into27', 'rest_other', 'n_rest_into27', 'n_rest_other', 'spans',
                    'n_grants_drawn', 'n_grants_drawn_into27', 'claims')}

CLAIM_KEYS = {'running': ('npr_first_month', 'npr_latest_dated_grant', 'npr_calendar_years_with_a_grant_running', 'npr_first_to_last_year')}
CLAIMS_HOW = {'running': 'a fact a sentence of claims.tsv states, from the same tables (see figfacts.derive): NPR\'s grants from grant_spans.tsv and org_timeline.tsv'}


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
