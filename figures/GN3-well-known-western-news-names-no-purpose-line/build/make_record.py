#!/usr/bin/env python3
"""Computes every number the figure prints from the tables under record/ and writes record.tsv (id, value, what, how, read_from,
read_from_sha256). Stops if a row of the card is not a news outlet of the United States or Western Europe at or over $1,500,000,
if the grants table and organisations.tsv disagree for a row, or if two rows have the same sum.
Usage: python3 -I -B build/make_record.py --out FILE   (refuses a file that exists)"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the scripts run with -I, which leaves their own folder off the path
from common import ORGS, GRANTS, BAND, WHOLE, LABELS, FLOOR, COUNTRIES, BAND_ON_CARD, read_tsv, sha256, write_tsv, month_year

a = sys.argv[1:]
if len(a) != 2 or a[0] != '--out':
    sys.exit('usage: python3 -I -B build/make_record.py --out FILE')
orgs = {r['organisation']: r for r in read_tsv(ORGS)}
grants = read_tsv(GRANTS)
band = {r['grant_id']: r for r in read_tsv(BAND)}
so, sg, sb = sha256(ORGS), sha256(GRANTS), sha256(BAND)
FO, FG, FB = 'record/organisations.tsv', 'record/grants_of_the_19.tsv', 'record/band_lines.tsv'
out = []


def put(i, v, what, how, rf, rs):
    out.append({'id': i, 'value': v, 'what': what, 'how': how, 'read_from': rf, 'read_from_sha256': rs})


rows = []
for name, label in LABELS.items():
    o = orgs[name]
    if o['category'] != 'News outlet' or o['country'] not in COUNTRIES or int(o['total_usd']) < FLOOR:
        sys.exit(f'not a row by the rule: {name}')
    gs = [g for g in grants if g['row_label'] == label]
    yrs = sorted(int(g['date'][:4]) for g in gs)
    mine = (sum(int(g['amount_usd']) for g in gs), len(gs), yrs[0], yrs[-1])
    theirs = (int(o['total_usd']), int(o['grants']), int(o['first_year']), int(o['last_year']))
    if mine != theirs:
        sys.exit(f'the grants table and organisations.tsv differ for {name}: {mine} {theirs}')
    listed = sorted({g['grantee_as_listed'] for g in gs})
    if listed != sorted(x.strip() for x in o['names_as_filed'].split('|')):
        sys.exit(f'listed names differ for {name}')
    rows.append((mine[0], name, label, mine, o))
rows.sort(key=lambda r: -r[0])
if len({r[0] for r in rows}) != len(rows):
    sys.exit('two rows have the same sum: the order is not set by the sum')
for k, (s, name, label, (t, n, f, l), o) in enumerate(rows, 1):
    rid = f'R{k:02d}'
    put(f'{rid}.LABEL', label, f'the label of the row of {name}', 'build/common.py LABELS', FO, so)
    put(f'{rid}.TOTAL', t, f'{label}: dollars committed, all grants', 'sum of amount_usd over its rows of grants_of_the_19.tsv; equals total_usd of organisations.tsv', f'{FG} ; {FO}', f'{sg} ; {so}')
    put(f'{rid}.GRANTS', n, f'{label}: grants', 'rows of grants_of_the_19.tsv; equals grants of organisations.tsv', f'{FG} ; {FO}', f'{sg} ; {so}')
    put(f'{rid}.FIRST', f, f'{label}: year of the first grant', 'earliest date', FG, sg)
    put(f'{rid}.LAST', l, f'{label}: year of the latest grant', 'latest date', FG, sg)
    put(f'{rid}.COUNTRY', o['country'], f'{label}: country label', 'country of organisations.tsv', FO, so)
T = sum(r[0] for r in rows); N = sum(r[3][1] for r in rows)
put('ROWS', len(rows), 'rows of the card', 'build/common.py LABELS', FO, so)
put('TOTAL_19', T, 'dollars committed to the 19', 'sum of the rows', FG, sg)
put('GRANTS_19', N, 'grants to the 19', 'sum of the rows', FG, sg)
put('FIRST_19', min(r[3][2] for r in rows), 'first year, the 19', 'earliest', FG, sg)
put('LAST_19', max(r[3][3] for r in rows), 'latest year, the 19', 'latest', FG, sg)
news = [o for o in orgs.values() if o['category'] == 'News outlet']
NT = sum(int(o['total_usd']) for o in news)
put('NEWS_N', len(news), 'news outlets in this repository\'s count', 'rows of organisations.tsv with category News outlet', FO, so)
put('NEWS_TOTAL', NT, 'dollars committed to those news outlets', 'sum of total_usd', FO, so)
put('NEWS_GRANTS', sum(int(o['grants']) for o in news), 'grants to those news outlets', 'sum of grants', FO, so)
put('SHARE_PCT', round(100 * T / NT), 'the 19 as a share of the news outlets, per cent, rounded', 'TOTAL_19 / NEWS_TOTAL', FO, so)
over = [o for o in news if int(o['total_usd']) >= FLOOR and o['organisation'] not in LABELS]
put('NOT_SHOWN_AT_FLOOR', len(over), 'other news outlets with $1,500,000 or more', 'organisations.tsv', FO, so)
put('MEDIA_N', len(orgs), 'media organisations of every class', 'rows of organisations.tsv', FO, so)
put('MEDIA_TOTAL', sum(int(o['total_usd']) for o in orgs.values()), 'dollars committed to them', 'sum of total_usd', FO, so)
three = [orgs['NPR'], orgs['CNN'], orgs['BBC']]
put('THREE_TOTAL', sum(int(o['total_usd']) for o in three), 'NPR, CNN and the BBC together', 'sum of total_usd', FO, so)
put('THREE_GRANTS', sum(int(o['grants']) for o in three), 'NPR, CNN and the BBC together, grants', 'sum of grants', FO, so)
bma = orgs['BBC Media Action']
put('BMA_TOTAL', bma['total_usd'], 'BBC Media Action (not a row)', 'organisations.tsv', FO, so)
put('BMA_GRANTS', bma['grants'], 'BBC Media Action, grants', 'organisations.tsv', FO, so)
put('BMA_CATEGORY', bma['category'], 'BBC Media Action, class', 'organisations.tsv', FO, so)
put('N_LINES', len(grants), 'purpose lines of the rows\' grants', 'rows of grants_of_the_19.tsv', FG, sg)
kw = re.compile(r'coverage|report|reporting|journalism', re.I)
put('LINES_WORDS', sum(1 for g in grants if kw.search(g['purpose'])), 'lines holding coverage, report, reporting or journalism', 'a search for words (not a class) over the purpose column', FG, sg)
gid = {g['grant_id']: g for g in grants}
for j, i in enumerate(BAND_ON_CARD, 1):
    g, b = gid[i], band[i]
    if g['purpose'] != b['purpose_whole'] or int(g['amount_usd']) != int(b['amount_usd']) or g['row_label'] != b['row_label']:
        sys.exit(f'the band line {i} differs from the grants table')
    put(f'B{j}.ID', i, f'top line {j}: the grant', 'build/common.py BAND_ON_CARD', FB, sb)
    put(f'B{j}.AMOUNT', g['amount_usd'], f'top line {j}: that grant\'s dollars', 'grants_of_the_19.tsv', FG, sg)
    put(f'B{j}.MONTH', month_year(g['date']), f'top line {j}: month and year', 'grants_of_the_19.tsv', FG, sg)
    put(f'B{j}.LISTED', g['grantee_as_listed'], f'top line {j}: grantee as listed', 'grants_of_the_19.tsv', FG, sg)
    put(f'B{j}.LABEL', g['row_label'], f'top line {j}: the row', 'grants_of_the_19.tsv', FG, sg)
    put(f'B{j}.TEXT', b['cut_that_passes'] or b['purpose_whole'], f'top line {j}: the words printed', 'cut_that_passes, else the whole line', FB, sb)
wl = read_tsv(WHOLE)
if len(wl) != 1:
    sys.exit('record/whole_list.tsv does not hold one row')
w, sw, FW = wl[0], sha256(WHOLE), 'record/whole_list.tsv'
put('WHOLE_TOTAL', w['total_usd'], 'dollars on the foundation\'s whole list of committed grants, every kind of grantee', 'total_usd of whole_list.tsv (summed from data/committed/grants_committed.tsv of this repository, sha256 in that row)', FW, sw)
put('WHOLE_GRANTS', w['grants'], 'grants on the whole list', 'grants of whole_list.tsv', FW, sw)
put('WHOLE_FIRST', w['first_year'], 'first year on the whole list', 'first_year of whole_list.tsv', FW, sw)
put('WHOLE_LAST', w['last_year'], 'latest year on the whole list', 'last_year of whole_list.tsv', FW, sw)
put('WHOLE_SHARE_PCT', f'{100 * T / int(w["total_usd"]):.2f}', 'the 19 as a share of the whole list, per cent, two places', 'TOTAL_19 / WHOLE_TOTAL', f'{FG} ; {FW}', f'{sg} ; {sw}')
write_tsv(Path(a[1]), ['id', 'value', 'what', 'how', 'read_from', 'read_from_sha256'], out)
print(f'record: {len(out)} rows; 19 rows of the card, ${T:,} in {N} grants')
