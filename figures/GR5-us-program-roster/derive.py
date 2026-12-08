#!/usr/bin/env python3
"""Recounts, from the repository's data/committed/ (the foundation's list of committed grants, the class of every listed grantee name
and the list's heading line), every number and name of the figure, and writes into <folder>:
  grants.tsv     the 144 media grants filed under "U.S. Program", with the part of each that is counted
  rows.tsv       the 53 media organisations with such a grant, in the figure's order
  divisions.tsv  the divisions the list files media grants under, with the dollars filed under each
  facts.tsv      the totals and counts the figure, the sentences of claims.tsv and LIMITS.md state
  record.tsv     every text element of the figure, with its text and the facts it rests on
Run from the repository root: python3 -I -B figures/GR5-us-program-roster/derive.py --out <folder>
It refuses a folder that is not empty and removes nothing. Standard library only, Python 3.10 or newer.
Rules: a media grant is a grant whose exact listed grantee name is classed, by my count, as a news outlet, a journalism organisation
or another media producer (data/committed/grantee_classification.tsv); its organisation is that table's display_name, or its brand
where display_name is empty. The column division may list several divisions, separated by "|": the grant's dollars are divided
equally among them, in exact fractions, and the grant is counted once under each. Amounts are drawn to the dollar, half up.
Organisations with equal dollars keep the order in which the list first prints a grant of theirs (the list runs newest first)."""
import argparse
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DIVISION = 'U.S. Program'
CLASSES = {'news_outlet': 'News outlet', 'journalism_org': 'Journalism organisation', 'media_content': 'Other media producer'}

# The fixed words of the figure (every other text is made from the counts below).
KICKER = 'Gates Foundation grants committed to media organisations: the division "U.S. Program"'
SUBTITLE = ('Every media organisation, by my count, with a grant that the Gates Foundation\'s own list of committed grants (updated {d}) '
            'files under its division "U.S. Program", largest first, with the dollars filed under that division and the number of such grants.')
LEGEND_HEAD = 'By my count:'
NOTE0 = ('A division is where the foundation\'s list files a grant today; the list applies today\'s divisions to old grants as well. '
         'A grant filed under several divisions is divided equally among them; it is counted here once.')
NOTE1 = 'Only the dollars filed under "U.S. Program" are shown; an organisation\'s grants filed under other divisions are not.'
FOOT0 = ('Commitments are promises that can be paid over years, not payments. A grant record shows money and its stated purpose, '
         'not what anyone published.')
FOOT1 = ('Source: Bill & Melinda Gates Foundation, Committed Grants (gatesfoundation.org/about/committed-grants), list updated {d}. '
         'Tables: github.com/kevinnbass/gates-foundation-media-grants; which grantees are news outlets is the author\'s classification; '
         'draft, not checked by a person.')

csv.field_size_limit(10 ** 9)


def read_quoted(path):
    """data/committed/ is tab-separated with standard csv quoting."""
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def write_plain(path, header, rows):
    """Every table this script writes is plain tab-separated text: no cell is quoted."""
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        for r in [header] + rows:
            cells = [str(c) for c in r]
            for c in cells:
                if '\t' in c or '\n' in c or '\r' in c:
                    raise SystemExit(f'a cell contains a tab or a line break: {c!r}')
            fh.write('\t'.join(cells) + '\n')


def half_up(fr):
    return int((Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def exact(fr):
    """An exact amount with two decimals (every part here is a whole dollar divided by 1 or 2)."""
    d = Decimal(fr.numerator) / Decimal(fr.denominator)
    if d != d.quantize(Decimal('0.01')):
        raise SystemExit(f'an amount is not whole cents: {fr}')
    return f'{d:.2f}'


def to_cents(fr):
    """An exact fraction rounded to the cent, half up (a division's total can come to thirds of a dollar)."""
    return f'{(Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP):.2f}'


def straight(name):
    return name.replace('\u2019', "'")


def divisions_of(cell):
    return [d.strip() for d in cell.split('|') if d.strip()]


def count(data):
    """Everything the figure and the claims rest on, from the three files of data/committed/."""
    grants = read_quoted(data / 'grants_committed.tsv')
    cls = {r['grantee']: r for r in read_quoted(data / 'grantee_classification.tsv')}
    source = read_quoted(data / 'SOURCE.tsv')
    updated = source[0]['updated_line'].strip('"')                       # "Updated 1 December, 2026"
    if not updated.startswith('Updated '):
        raise SystemExit(f'SOURCE.tsv: heading line not read: {updated!r}')
    list_date = updated[len('Updated '):].replace(',', '')                  # "1 December 2026"
    media = []
    for line, g in enumerate(grants, start=2):
        c = cls.get(g['grantee'])
        if g['grantee'].strip() and c and c['class'] in CLASSES:
            amt = Fraction(g['amount_usd'])
            if amt.denominator != 1:
                raise SystemExit(f'not a whole-dollar amount: {g["grant_id"]}')
            media.append(dict(g, line=line, org=c['display_name'] or c['brand'], cls=CLASSES[c['class']], amt=amt, divs=divisions_of(g['division'])))
    org_cls, org_total = {}, {}
    for g in media:
        if org_cls.setdefault(g['org'], g['cls']) != g['cls']:
            raise SystemExit(f'two classes for one organisation: {g["org"]}')
        org_total[g['org']] = org_total.get(g['org'], 0) + g['amt']
    by_div = {}
    for g in media:
        if not g['divs']:
            raise SystemExit(f'a media grant with no division: {g["grant_id"]}')
        for d in g['divs']:
            by_div[d] = by_div.get(d, 0) + g['amt'] / len(g['divs'])
    usp = [g for g in media if DIVISION in g['divs']]
    rows = {}
    for g in usp:
        r = rows.setdefault(g['org'], {'org': g['org'], 'cls': g['cls'], 'grants': 0, 'usd': Fraction(0), 'first_line': g['line']})
        r['grants'] += 1
        r['usd'] += g['amt'] / len(g['divs'])
    ranked = sorted(rows.values(), key=lambda r: (-r['usd'], r['first_line']))
    return dict(updated=updated, list_date=list_date, media=media, org_cls=org_cls, org_total=org_total, by_div=by_div, usp=usp, ranked=ranked)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='a new or empty folder')
    ap.add_argument('--data', default=str(ROOT / 'data' / 'committed'), help='the folder of the list (default: the repository\'s data/committed/)')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f'{out} is not empty; give a new folder')
    out.mkdir(parents=True, exist_ok=True)
    C = count(Path(a.data))
    ranked, usp, media = C['ranked'], C['usp'], C['media']

    # grants.tsv: the grants filed under the division, in the list's order
    write_plain(out / 'grants.tsv',
                ['grant_id', 'date_committed', 'grantee_as_the_list_prints_it', 'organisation', 'class', 'amount_usd', 'division_as_the_list_prints_it',
                 'divisions_on_the_grant', 'usd_counted_under_us_program', 'line_on_the_list'],
                [[g['grant_id'], g['date'], g['grantee'], g['org'], g['cls'], g['amount_usd'], g['division'], len(g['divs']),
                  exact(g['amt'] / len(g['divs'])), g['line']] for g in usp])

    # rows.tsv: the figure's rows
    rows_out = []
    for i, r in enumerate(ranked, start=1):
        rows_out.append([i, r['org'], straight(r['org']), r['cls'], r['grants'], exact(r['usd']), half_up(r['usd']), C['org_total'][r['org']], r['first_line']])
    write_plain(out / 'rows.tsv', ['place', 'organisation', 'name_as_drawn', 'class', 'grants_filed_under_us_program', 'usd_filed_under_us_program',
                                   'usd_as_drawn', 'usd_on_the_whole_list', 'first_line_on_the_list'], rows_out)

    # divisions.tsv: every division with media grants filed under it, largest first
    divs = sorted(C['by_div'].items(), key=lambda t: (-t[1], t[0]))
    write_plain(out / 'divisions.tsv', ['place', 'division', 'usd_filed_under_it_to_the_cent'], [[i, d, to_cents(v)] for i, (d, v) in enumerate(divs, start=1)])

    # facts.tsv
    total = sum(r['usd'] for r in ranked)
    media_usd = sum(g['amt'] for g in media)
    by_class = {c: sum(1 for r in ranked if r['cls'] == c) for c in CLASSES.values()}
    whole = [r for r in ranked if r['usd'] == C['org_total'][r['org']]]
    halves = [r for r in ranked if r['usd'].denominator != 1]
    multi = [g for g in usp if len(g['divs']) > 1]
    drawn_sum = sum(half_up(r['usd']) for r in ranked)
    usp_place = [d for d, _ in divs].index(DIVISION) + 1
    facts = [
        ['list.updated_line', C['updated'], 'data/committed/SOURCE.tsv: column updated_line (the heading line of the saved download)'],
        ['list.date', C['list_date'], 'the date in that heading line, as the figure prints it'],
        ['media.usd', media_usd, 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee, the rows whose class is news_outlet, journalism_org or media_content: sum of amount_usd'],
        ['media.organisations', len(C['org_cls']), 'the same rows: count of distinct organisations (display_name, or brand where it is empty)'],
        ['media.divisions', len(divs), 'divisions.tsv: rows (divisions with media grants filed under them)'],
        ['usp.grants', len(usp), 'grants.tsv: rows (media grants whose division cell lists "U.S. Program")'],
        ['usp.organisations', len(ranked), 'rows.tsv: rows'],
        ['usp.usd_exact', exact(total), 'rows.tsv: sum of usd_filed_under_us_program (exact)'],
        ['usp.usd_drawn', half_up(total), 'usp.usd_exact rounded to the dollar, half up'],
        ['usp.usd_drawn_rows_added', drawn_sum, 'rows.tsv: sum of usd_as_drawn'],
    ]
    facts += [[f'usp.class.{c}', n, f'rows.tsv: rows whose class is {c}'] for c, n in by_class.items()]
    facts += [
        ['usp.grants_with_several_divisions', len(multi), 'grants.tsv: rows with divisions_on_the_grant above 1'],
        ['usp.amounts_not_whole', '; '.join(f'{r["org"]} {exact(r["usd"])}' for r in halves), 'rows.tsv: usd_filed_under_us_program not a whole dollar'],
        ['usp.organisations_wholly_under_it', len(whole), 'rows.tsv: rows whose usd_filed_under_us_program equals usd_on_the_whole_list'],
        ['usp.names_drawn_with_a_straight_apostrophe', '; '.join(r['org'] for r in ranked if r['org'] != straight(r['org'])), 'rows.tsv: organisation has a typographic apostrophe, name_as_drawn a straight one'],
        ['usp.place_among_divisions', usp_place, 'divisions.tsv: place of "U.S. Program"'],
        ['usp.share_of_media_pct', f'{float(total / media_usd) * 100:.1f}', 'usp.usd_exact / media.usd, as a percentage to one decimal'],
    ]
    write_plain(out / 'facts.tsv', ['key', 'value', 'how'], facts)

    # record.tsv: every text element of the figure
    rec = [
        ['U.kicker', 'kicker', KICKER, '', ''],
        ['U.title', 'title', f'${half_up(total):,} in {len(usp)} grants to {len(ranked)} media organisations is filed under "U.S. Program"', '',
         'usp.usd_drawn; usp.grants; usp.organisations'],
        ['U.subtitle', 'subtitle', SUBTITLE.format(d=C['list_date']), '', 'list.date; rows.tsv (every row, its order)'],
        ['U.legendhead', 'legend_head', LEGEND_HEAD, '', ''],
    ]
    for j, c in enumerate(CLASSES.values()):
        rec.append([f'U.legend{j}', 'legend', f'{c.lower()} ({by_class[c]})', c, f'usp.class.{c}'])
    for i, r in enumerate(ranked):
        p = f'rows.tsv place {i + 1}'
        rec += [[f'U.{i}.place', 'place', str(i + 1), '', p],
                [f'U.{i}.name', 'name', straight(r['org']), r['cls'], p],
                [f'U.{i}.grants', 'grants', f'{r["grants"]} grant' + ('' if r['grants'] == 1 else 's'), '', p],
                [f'U.{i}.usd', 'amount', f'${half_up(r["usd"]):,}', '', p]]
    rec += [['U.note0', 'note', NOTE0, '', 'grants.tsv columns divisions_on_the_grant and usd_counted_under_us_program'],
            ['U.note1', 'note', NOTE1, '', 'rows.tsv columns usd_filed_under_us_program and usd_on_the_whole_list'],
            ['U.foot0', 'foot', FOOT0, '', ''],
            ['U.foot1', 'foot', FOOT1.format(d=C['list_date']), '', 'list.date']]
    write_plain(out / 'record.tsv', ['id', 'kind', 'text', 'class', 'facts'], rec)
    print(f'derived: {len(usp)} grants, {len(ranked)} organisations, {len(divs)} divisions, {len(facts)} facts, {len(rec)} record rows')


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    main()
