#!/usr/bin/env python3
"""Recounts, from the repository's data/committed/ (the foundation's list of committed grants and the class of every listed grantee),
the four tables of input/tables/ (the figure is drawn from three;
first_grant_by_year.tsv is recounted and compared only), and the facts and grant rows the figure states. Run from the repository root:
  python3 -I -B figures/GR1-grants-running/derive.py --out <folder>
Writes into <folder>: tables/grant_spans.tsv, tables/running_by_year.tsv, tables/org_timeline.tsv, tables/first_grant_by_year.tsv
facts.tsv and rows.tsv; reproduce_figure.py compares them with this folder's copies. Standard library only; removes nothing.
Rules: a media grant is a grant whose exact listed grantee name is classed (by my count) as a news outlet, a journalism organisation
or another media producer; amounts are rounded to the dollar; a grant runs from the month of its date for its listed duration
(column months); an organisation's first grant is the earliest grant date on the list for it."""
import argparse
import collections
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE / 'build'))
import figfacts as F  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--data', default=str(ROOT / 'data' / 'committed'))
a = ap.parse_args()
OUT = Path(a.out)
(OUT / 'tables').mkdir(parents=True, exist_ok=True)
DATA = Path(a.data)
csv.field_size_limit(10**9)


def T(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def W(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


grants = T(DATA / 'grants_committed.tsv')
cls = {r['grantee']: r for r in T(DATA / 'grantee_classification.tsv')}
CAT = {'news_outlet': 'News outlet', 'journalism_org': 'Journalism organisation', 'media_content': 'Other media producer'}
med = []
for g in grants:
    c = cls.get(g['grantee'])
    if g['grantee'].strip() and c and c['class'] in CAT:
        med.append(dict(g, k=CAT[c['class']], org=c['display_name'] or c['brand'], octry=c['country'], amt=int(round(float(g['amount_usd'])))))
TOTAL = sum(g['amt'] for g in med)
byorg = collections.defaultdict(list)
for g in med:
    byorg[g['org']].append(g)


def span(g):
    y, m = int(g['date'][:4]), int(g['date'][5:7])
    mo = int(float(g['months']))
    assert mo >= 1
    e = y * 12 + (m - 1) + mo - 1
    return (y, m), (e // 12, e % 12 + 1)


rows = []
for g in sorted(med, key=lambda g: (g['org'], g['date'], g['grant_id'])):
    (y, m), (ey, em) = span(g)
    rows.append([g['org'], g['k'], g['octry'], g['grant_id'], f'{y}-{m:02d}', g['months'], f'{ey}-{em:02d}', g['amt']])
W(OUT / 'tables' / 'grant_spans.tsv', ['organisation', 'class', 'organisation_country', 'grant_id', 'first_month', 'months_listed', 'last_month', 'usd_committed'], rows)
first = {n: min(g['date'][:4] for g in gs) for n, gs in byorg.items()}
ry = []
for Y in range(1997, 2031):
    run = [g for g in med if span(g)[0][0] <= Y <= span(g)[1][0]]
    ry.append([Y, len(run), len({g['org'] for g in run}), len({g['org'] for g in run if g['k'] == 'News outlet'}),
               len({g['org'] for g in run if g['k'] == 'Journalism organisation'}), len({g['org'] for g in run if g['k'] == 'Other media producer'}),
               sum(1 for n, y in first.items() if y == str(Y)), sum(g['amt'] for g in med if g['date'][:4] == str(Y))])
W(OUT / 'tables' / 'running_by_year.tsv', ['year', 'grants_running', 'organisations_with_a_running_grant', 'news_outlets', 'journalism_organisations',
  'other_media_producers', 'organisations_with_their_first_grant_this_year', 'usd_committed_in_grants_dated_this_year'], ry)
ot = []
for n, gs in byorg.items():
    yrs = sorted({g['date'][:4] for g in gs})
    ends = max(span(g)[1] for g in gs)
    runyears = set()
    for g in gs:
        s, e = span(g)
        runyears.update(range(s[0], e[0] + 1))
    ot.append([n, gs[0]['k'], gs[0]['octry'], len(gs), sum(g['amt'] for g in gs), yrs[0], yrs[-1], len(yrs), len(runyears), f'{ends[0]}-{ends[1]:02d}'])
ot.sort(key=lambda r: (-r[8], -r[4]))
W(OUT / 'tables' / 'org_timeline.tsv', ['organisation', 'class', 'country', 'grants', 'usd_committed', 'first_grant_year', 'last_grant_year',
  'years_with_a_new_grant', 'years_with_a_grant_running', 'last_listed_month'], ot)
fg = sorted(((first[n], n, gs[0]['k'], gs[0]['octry'], sum(g['amt'] for g in gs if g['date'][:4] == first[n]), sum(g['amt'] for g in gs), len(gs))
             for n, gs in byorg.items()), key=lambda r: (r[0], -r[5]))
W(OUT / 'tables' / 'first_grant_by_year.tsv', ['first_grant_year', 'organisation', 'class', 'country', 'usd_committed_in_first_year', 'usd_committed_in_all', 'grants_in_all'], fg)
# the grant rows this figure counts
W(OUT / 'rows.tsv', ['grant_id', 'date_committed', 'months_listed', 'first_month', 'last_month', 'grantee_as_listed', 'amount_usd', 'grantee_country',
  'organisation_on_figure', 'category', 'organisation_country_on_figure'],
  [[g['grant_id'], g['date'], g['months'], f'{span(g)[0][0]}-{span(g)[0][1]:02d}', f'{span(g)[1][0]}-{span(g)[1][1]:02d}', g['grantee'], g['amount_usd'],
    g['country'], g['org'], g['k'], g['octry']] for g in sorted(med, key=lambda g: (g['date'], g['grant_id']))])
# the facts the figure states, from the four tables as written (figfacts.derive, the same function the builder uses)
D = F.derive(F.load(OUT / 'tables'))
facts = [['media.grants', len(med), 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee: rows whose class is news_outlet, journalism_org or media_content'],
         ['media.usd', TOTAL, 'the same rows: sum of amount_usd, each rounded to the dollar'],
         ['media.organisations', len(byorg), 'the same rows: count of distinct display_name (brand where display_name is empty)']]
facts += F.fact_rows(D, 'running')
W(OUT / 'facts.tsv', ['key', 'value', 'how'], facts)
print(f'media grants {len(med)}; dollars {TOTAL}; organisations {len(byorg)}; facts {len(facts)}; rows {len(med)}')
