#!/usr/bin/env python3
"""The checks of this folder a reader can repeat. Run from the repository root:
  python3 -I -B figures/GR5-us-program-roster/check_entry.py --out <new folder>
  python3 -I -B figures/GR5-us-program-roster/check_entry.py --out <new folder> --self-test
Standard library only, Python 3.10 or newer; writes only into <new folder> (refused if it exists); removes nothing.
Checks (each prints one line; REPRODUCED and exit 0 when all are met, else NOT REPRODUCED and exit 1):
  1 tables     derive.py rebuilds grants.tsv, rows.tsv, divisions.tsv, facts.tsv and record.tsv: the same bytes as this folder's
  2 page       build/build.py --page-only writes the page; its sha256 is the one in expected/page.sha256
  3 elements   every element of elements.tsv (its text, read from the render) is the text of its row of record.tsv, in order
  4 as drawn   this script counts the list again itself, from data/committed/, and compares every name, class mark, grant count,
               amount and bar of the page, the title's three numbers and the legend's three counts with that count
  5 sentences  every sentence of the figure, of claims.tsv and of LIMITS.md that contains one of the words every, everything, only,
               none, most, largest, first, all, each or last is tested against that count; so is every sentence limits_sentences() writes
  6 claims     every sentence of claims.tsv is written again from that count and must be the same, word for word
--self-test makes planted faults, each in a copy, and requires the check named beside it to refuse the copy; a fault counts as caught
only when that check ran and reported it. With every fault caught the run ends NOT REPRODUCED (exit 1), since the copies do not
reproduce; a fault not caught ends SELF-TEST FAILED (exit 3)."""
import argparse
import csv
import hashlib
import re
import shutil
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True
FIG = Path(__file__).resolve().parent
ROOT = FIG.parent.parent
DATA = ROOT / 'data' / 'committed'
DIVISION = 'U.S. Program'
CLASSES = {'news_outlet': 'News outlet', 'journalism_org': 'Journalism organisation', 'media_content': 'Other media producer'}
COLOR_CLASS = {'#C96442': 'News outlet', '#3A6EA5': 'Journalism organisation', '#B8962E': 'Other media producer'}
TABLES = ('grants.tsv', 'rows.tsv', 'divisions.tsv', 'facts.tsv', 'record.tsv')
WORDS = re.compile(r'\b(every|everything|only|none|most|largest|first|all|each|last)\b', re.I)
BARMAX, BARMIN = 395, 1.5
csv.field_size_limit(10 ** 9)


# ---------------------------------------------------------------------------------------------------------------- the count
def read_quoted(path):
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def read_plain(path):
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def half_up(fr):
    return int((Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def money(n):
    return f'${n:,}'


def cents(fr):
    return f'${Decimal(fr.numerator) / Decimal(fr.denominator):,.2f}'


def count(data):
    """The list counted again, without derive.py: every media organisation with a grant filed under the division."""
    grants = read_quoted(data / 'grants_committed.tsv')
    cls = {r['grantee']: r for r in read_quoted(data / 'grantee_classification.tsv')}
    updated = read_quoted(data / 'SOURCE.tsv')[0]['updated_line'].strip('"')
    K = {'list_date': updated.replace('Updated ', '').replace(',', ''), 'orgs': {}, 'divs': {}, 'media_usd': 0, 'media_orgs': set(), 'grants': [], 'all_total': {}}
    for line, g in enumerate(grants, start=2):
        c = cls.get(g['grantee'])
        if not (g['grantee'].strip() and c and c['class'] in CLASSES):
            continue
        org, amt = c['display_name'] or c['brand'], Fraction(g['amount_usd'])
        ds = [d.strip() for d in g['division'].split('|') if d.strip()]
        K['media_usd'] += amt
        K['media_orgs'].add(org)
        K['all_total'][org] = K['all_total'].get(org, 0) + amt
        for d in ds:
            K['divs'][d] = K['divs'].get(d, 0) + amt / len(ds)
        if DIVISION in ds:
            o = K['orgs'].setdefault(org, {'name': org, 'cls': CLASSES[c['class']], 'grants': 0, 'usd': Fraction(0), 'first_line': line})
            o['grants'] += 1
            o['usd'] += amt / len(ds)
            K['grants'].append({'id': g['grant_id'], 'org': org, 'amt': amt, 'n_divs': len(ds), 'divs': ds, 'grantee': g['grantee'], 'basis': c['basis']})
    K['ranked'] = sorted(K['orgs'].values(), key=lambda o: (-o['usd'], o['first_line']))
    for i, o in enumerate(K['ranked'], start=1):
        o['place'], o['drawn'], o['total'] = i, half_up(o['usd']), K['all_total'][o['name']]
    K['by_name'] = {o['name'].replace('\u2019', "'"): o for o in K['ranked']}
    K['total'] = sum(o['usd'] for o in K['ranked'])
    K['div_rank'] = sorted(K['divs'], key=lambda d: (-K['divs'][d], d))
    K['list_grants'] = len(grants)
    nodiv = [g for g in grants if not g['division'].strip()]
    K['no_division'] = len(nodiv)
    K['no_division_media'] = sum(1 for g in nodiv if g['grantee'] in cls and cls[g['grantee']]['class'] in CLASSES)
    return K


# ---------------------------------------------------------------------------------------------------------------- the page as drawn
class Page(HTMLParser):
    """Reads the page build/build.py writes: per row the place, class mark, name, grant count, bar width and amount; and every data-el text."""

    def __init__(self):
        super().__init__()
        self.rows, self.legend, self.text, self.stack, self.cur, self.mk = [], [], {}, [], None, None

    def handle_starttag(self, tag, attrs):
        if tag in ('meta', 'br', 'img', 'link'):
            return
        a = dict(attrs)
        style = a.get('style') or ''
        cl = a.get('class') or ''
        if tag == 'div' and cl == 'rr':
            self.cur = {'marks': [], 'mark_styles': []}
            self.rows.append(self.cur)
        if cl == 'mk':
            m = re.search(r'background:(#[0-9A-Fa-f]{6})', style)
            self.mk = m.group(1).upper() if m else None
            if self.cur is not None:
                self.cur['marks'].append(self.mk)
                self.cur['mark_styles'].append(style)
        if cl == 'bar' and self.cur is not None:
            self.cur['bar'] = float(re.search(r'width:([0-9.]+)px', style).group(1))
            self.cur['bar_color'] = re.search(r'background:(#[0-9A-Fa-f]{6})', style).group(1).upper()
        self.stack.append(a.get('data-el'))

    def handle_endtag(self, tag):
        el = self.stack.pop() if self.stack else None
        if el and el.startswith('U.legend') and el != 'U.legendhead':
            self.legend.append((el, self.mk))

    def handle_data(self, data):
        for el in reversed(self.stack):
            if el:
                self.text[el] = self.text.get(el, '') + data
                if self.cur is not None and re.fullmatch(r'U\.\d+\.(place|name|grants|usd)', el):
                    self.cur[el.split('.')[2]] = self.text[el]
                break


def read_page(path):
    p = Page()
    p.feed(Path(path).read_text(encoding='utf-8'))
    for r in p.rows:
        for k in ('place', 'name', 'grants', 'usd'):
            r.setdefault(k, None)
    return p


def check_drawn(page_path, K):
    """Check 4: names, class marks, grant counts, amounts, bars, title and legend against the count."""
    P = read_page(page_path)
    bad = []
    if len(P.rows) != len(K['ranked']):
        bad.append(f'{len(P.rows)} rows drawn, {len(K["ranked"])} counted')
    vmax = max(o['drawn'] for o in K['ranked'])
    n_ok = {'names': 0, 'marks': 0, 'grants': 0, 'amounts': 0, 'bars': 0}
    for r, o in zip(P.rows, K['ranked']):
        want_name = o['name'].replace('\u2019', "'")
        if r['place'] != str(o['place']):
            bad.append(f'place {o["place"]}: drawn {r["place"]!r}')
        if r['name'] == want_name:
            n_ok['names'] += 1
        else:
            bad.append(f'place {o["place"]}: name drawn {r["name"]!r}, the classification groups the grants under {o["name"]!r}')
        mark = COLOR_CLASS.get(r['marks'][0] if r['marks'] else None)
        if mark == o['cls'] and COLOR_CLASS.get(r.get('bar_color')) == o['cls']:
            n_ok['marks'] += 1
        else:
            bad.append(f'place {o["place"]} {want_name}: class mark drawn {mark}, bar colour {COLOR_CLASS.get(r.get("bar_color"))}; classed {o["cls"]}')
        g = f'{o["grants"]} grant' + ('' if o['grants'] == 1 else 's')
        if r['grants'] == g:
            n_ok['grants'] += 1
        else:
            bad.append(f'place {o["place"]} {want_name}: drawn {r["grants"]!r}, counted {g!r}')
        if r['usd'] == money(o['drawn']):
            n_ok['amounts'] += 1
        else:
            bad.append(f'place {o["place"]} {want_name}: drawn {r["usd"]!r}, counted {money(o["drawn"])} ({cents(o["usd"])})')
        want_bar = round(max(BARMAX * o['drawn'] / vmax, BARMIN), 2)
        if r.get('bar') is not None and abs(r['bar'] - want_bar) < 0.006:
            n_ok['bars'] += 1
        else:
            bad.append(f'place {o["place"]} {want_name}: bar {r.get("bar")} CSS px, on the scale {want_bar}')
    title = f'{money(half_up(K["total"]))} in {len(K["grants"])} grants to {len(K["ranked"])} media organisations is filed under "U.S. Program"'
    if P.text.get('U.title') != title:
        bad.append(f'title drawn {P.text.get("U.title")!r}, counted {title!r}')
    for j, (c, color) in enumerate(zip(CLASSES.values(), ('#C96442', '#3A6EA5', '#B8962E'))):
        want = f'{c.lower()} ({sum(1 for o in K["ranked"] if o["cls"] == c)})'
        if P.text.get(f'U.legend{j}') != want:
            bad.append(f'legend {j}: drawn {P.text.get(f"U.legend{j}")!r}, counted {want!r}')
        if dict(P.legend).get(f'U.legend{j}') != color:
            bad.append(f'legend {j}: mark colour {dict(P.legend).get(f"U.legend{j}")}, wanted {color}')
    return bad, n_ok, P


# ---------------------------------------------------------------------------------------------------------------- the sentences
def sentences(text):
    t = text.replace('U.S.', 'U\u2024S\u2024')
    return [s.replace('U\u2024S\u2024', 'U.S.').strip() for s in re.split(r'(?<=\.)\s+(?=[A-Z0-9"$`])', t) if s.strip()]


def drawn_amounts(P):
    return [int(r['usd'].replace('$', '').replace(',', '')) for r in P.rows]


def t_every_largest_first(K, P):
    names = [r['name'] for r in P.rows]
    want = {o['name'].replace('\u2019', "'") for o in K['ranked']}
    a = drawn_amounts(P)
    ok = sorted(names) == sorted(want) and len(names) == len(set(names)) and all(x >= y for x, y in zip(a, a[1:]))
    ok = ok and all(r['usd'] == money(K['by_name'][r['name']]['drawn']) and r['grants'].split()[0] == str(K['by_name'][r['name']]['grants'])
                    for r in P.rows if r['name'] in K['by_name'])
    return ok, f'{len(names)} names drawn, {len(want)} organisations with a grant filed under the division; amounts never rise down the list'


def t_equal_split(K, P):
    multi = [g for g in K['grants'] if g['n_divs'] > 1]
    by_org = {}
    for g in K['grants']:
        by_org.setdefault(g['org'], []).append(g)
    ok = all(K['orgs'][o]['usd'] == sum(g['amt'] / g['n_divs'] for g in gs) and K['orgs'][o]['grants'] == len(gs) for o, gs in by_org.items())
    ok = ok and sum(int(r['grants'].split()[0]) for r in P.rows) == len(K['grants']) == len({g['id'] for g in K['grants']})
    return ok, f'{len(multi)} of {len(K["grants"])} grants list several divisions; each counted once; drawn counts add to {len(K["grants"])}'


def t_only_division(K, P):
    other = [o for o in K['ranked'] if o['usd'] != o['total']]
    ok = all(r['name'] in K['by_name'] and r['usd'] == money(K['by_name'][r['name']]['drawn']) for r in P.rows)
    ok = ok and all(money(half_up(o['total'])) != money(o['drawn']) for o in other)
    ok = ok and P.text.get('U.title', '').startswith(money(half_up(K['total'])))
    return ok, f'every amount and the title are the dollars filed under the division; {len(other)} of {len(K["ranked"])} with more on the list'


def t_ties(K, P):
    groups = {}
    for o in K['ranked']:
        groups.setdefault(o['usd'], []).append(o)
    ties = [g for g in groups.values() if len(g) > 1]
    ok = all([o['first_line'] for o in g] == sorted(o['first_line'] for o in g) for g in ties)
    nm = lambda g: [o['name'].replace('\u2019', "'") for o in g]
    want = '; '.join(', '.join(nm(g)[:-1]) + ', then ' + nm(g)[-1] + f', at {money(g[0]["drawn"])}' for g in ties)
    return ok, want


def t_rounding(K, P):
    halves = [o for o in K['ranked'] if o['usd'].denominator != 1]
    added = sum(drawn_amounts(P))
    return (added == half_up(K['total']),
            f'{len(halves)} not whole: ' + '; '.join(f'{o["name"]} {cents(o["usd"])} drawn {money(o["drawn"])}' for o in halves) +
            f'; total {cents(K["total"])} drawn {money(half_up(K["total"]))}; drawn amounts add to {money(added)}')


def t_bars(K, P):
    vmax = max(o['drawn'] for o in K['ranked'])
    floor = [r['name'] for r in P.rows if r.get('bar') == BARMIN]
    ok = all(abs(r['bar'] - max(BARMAX * int(r['usd'][1:].replace(',', '')) / vmax, BARMIN)) < 0.006 for r in P.rows)
    return ok, f'largest {money(vmax)} at {BARMAX} CSS px; at the {BARMIN} px floor: ' + ', '.join(floor)


def t_apostrophe(K, P):
    curly = [o['name'] for o in K['ranked'] if '\u2019' in o['name']]
    drawn = [r['name'] for r in P.rows]
    return curly == ['Lapham\u2019s Quarterly'] and "Lapham's Quarterly" in drawn, 'names with a typographic apostrophe: ' + ', '.join(curly)


def folder_grants(fig=None):
    return read_plain((fig or FIG) / 'grants.tsv')


def t_parent(K, P, fig=None):
    """This folder's grants.tsv, row by row, against this script's own count: grant id, the grantee as the list prints it, and the
    organisation the classification groups that listed name under."""
    rows = folder_grants(fig)
    got = [(r['grant_id'], r['grantee_as_the_list_prints_it'], r['organisation']) for r in rows]
    want = [(g['id'], g['grantee'], g['org']) for g in K['grants']]
    return got == want, f'{sum(1 for a, b in zip(got, want) if a == b)} of {len(want)} rows of grants.tsv (grant id, grantee as printed, organisation) are the count\'s'


def printed_names(K):
    """Per organisation drawn, the names the list prints for its grants, in the order the list first prints each."""
    names = {}
    for g in K['grants']:
        names.setdefault(g['org'], {}).setdefault(g['grantee'], []).append(g)
    return names


def t_names(K, P):
    names = printed_names(K)
    two = {o: n for o, n in names.items() if len(n) > 1}
    ok = sum(len(n) for n in names.values()) == len({g['grantee'] for g in K['grants']}) and len(names) == len(K['ranked'])
    for o, n in two.items():
        drawn = next((r['usd'] for r in P.rows if r['name'] == o.replace('\u2019', "'")), None) if P else money(K['orgs'][o]['drawn'])
        ok = ok and all(g['n_divs'] == 1 for gs in n.values() for g in gs) and drawn == money(sum(g['amt'] for gs in n.values() for g in gs))
        ok = ok and len({gs[0]['basis'] for gs in n.values()}) == 1
    return ok, f'{len(names)} organisations drawn, {sum(len(n) for n in names.values())} names printed; {len(two)} drawn amount adds two printed names'


def t_list_total(K, P):
    multi = [g for g in K['grants'] if g['n_divs'] > 1]
    listed = sum(g['amt'] for g in K['grants'])
    other = sum(g['amt'] - g['amt'] / g['n_divs'] for g in multi)
    ok = listed - other == K['total'] and len({tuple(g['divs']) for g in multi}) == 1 and all(g['n_divs'] == 2 for g in multi)
    return ok, f'{cents(listed)} on the list, {cents(other)} counted under the other division, {cents(K["total"])} here'


# Each sentence the checks test, with its test. A sentence with a number in it is written again from the count by its maker.
def limits_sentences(K):
    ties = t_ties(K, None)[1]
    halves = [o for o in K['ranked'] if o['usd'].denominator != 1]
    vmax = max(o['drawn'] for o in K['ranked'])
    floor = [o for o in K['ranked'] if BARMAX * o['drawn'] / vmax < BARMIN]
    other = [o for o in K['ranked'] if o['usd'] != o['total']]
    multi = [g for g in K['grants'] if g['n_divs'] > 1]
    other_div = [d for d in (multi[0]['divs'] if multi else []) if d != DIVISION]
    names = printed_names(K)
    differ = [o for o, n in names.items() if o not in n]
    two = [(o, n) for o, n in names.items() if len(n) > 1]

    def listed(n, gs):
        return f'{len(gs)} grant' + ('' if len(gs) == 1 else 's') + f' listed to "{n}" ({money(sum(g["amt"] for g in gs))})'
    two_s = '; '.join(f'{o}, {money(K["orgs"][o]["drawn"])}, is ' + ' and '.join(listed(n, gs) for n, gs in n_.items()) +
                      f'; the classification groups the two as {next(iter(n_.values()))[0]["basis"].split(": ", 1)[-1]}' for o, n_ in two)
    S = {
        'ties': (f'Organisations with equal dollars are in the order of the line on which the list first prints a grant of theirs (the list runs from the newest grant down): {ties}.', t_ties),
        'several': (f'{len(multi)} of the {len(K["grants"])} grants list two divisions each, ' + ' and '.join(f'"{d}"' for d in multi[0]['divs']) + '.', t_list_total),
        'several2': ('Their dollars are divided equally among the divisions they list, and each of them is counted once in its organisation\'s number of grants.', t_equal_split),
        'listtotal': (f'The {len(K["grants"])} grants come to {cents(sum(g["amt"] for g in K["grants"]))} on the list; {cents(sum(g["amt"] - g["amt"] / g["n_divs"] for g in multi))} of that is counted under "{other_div[0]}", not here.', t_list_total),
        'rounding1': ('Amounts are drawn to the dollar, half up.', t_rounding),
        'rounding2': (f'One organisation\'s amount is not a whole dollar before rounding: ' + '; '.join(f'{o["name"]}, {cents(o["usd"])}, drawn as {money(o["drawn"])}' for o in halves) + '.', t_rounding),
        'rounding3': (f'The title\'s total is {cents(K["total"])}, drawn as {money(half_up(K["total"]))}; the {len(K["ranked"])} amounts as drawn add to {money(sum(o["drawn"] for o in K["ranked"]))}.', t_rounding),
        'others': (f'{len(other)} of the {len(K["ranked"])} have other grants, or parts of grants, filed under other divisions; those dollars are not drawn (`rows.tsv`, column usd_on_the_whole_list).', t_only_division),
        'bars1': (f'Bars are on one scale: {money(vmax)} is {BARMAX} CSS pixels ({BARMAX * 2.5} pixels in the picture).', t_bars),
        'bars2': (f'A bar is never drawn shorter than {BARMIN} CSS pixels; ' + ' and '.join(f'{o["name"]} ({money(o["drawn"])})' for o in floor) + ' are drawn at that length.', t_bars),
        'apostrophe': ("Lapham's Quarterly is printed in the tables with a typographic apostrophe (U+2019) in place of the straight one the figure draws.", t_apostrophe),
        'parent': ('A grant listed to a parent body or a host is counted where the classification groups that listed name under the organisation drawn, and not otherwise.', t_parent),
        'count144': (f'One such name can group several names the list prints, and it can differ from the name the list prints; `grants.tsv` gives the grantee of each of the {len(K["grants"])} grants as the list prints it.', t_parent),
        'names54': (f'The {len(names)} names drawn stand for {sum(len(n) for n in names.values())} names the list prints.', t_names),
        'names37': (f'{len(differ)} of the {len(names)} names drawn are not the name the list prints for the grantee.', t_names),
        'names_two': (f'{"One" if len(two) == 1 else len(two)} drawn amount adds grants the list prints under two names: {two_s} (`data/committed/grantee_classification.tsv`, column basis).', t_names),
        'names_one': (f'The other {len(names) - len(two)} amounts are grants listed under one name.', t_names),
    }
    return S


def figure_tests():
    return {'U.subtitle': t_every_largest_first, 'U.note0': t_equal_split, 'U.note1': t_only_division}


ORD_WORDS = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh'}
ORD_RE = r'(first|second|third|fourth|fifth|sixth|seventh|\d+(?:st|nd|rd|th))'
NUM_WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
CLASS_RE = r'(news outlet|journalism organisation|other media producer)'


def ordn(k):
    if k in ORD_WORDS:
        return ORD_WORDS[k]
    return f'{k}' + ('th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th'))


def ord_value(w):
    rev = {v: k for k, v in ORD_WORDS.items()}
    return rev[w] if w in rev else int(re.match(r'\d+', w).group(0))


def plural(n, one, many):
    return f'{n} {one if n == 1 else many}'


def claim_rows(K):
    """Each row of claims.tsv (n, from, claim, kind, rests_on), written again from the count. A sentence of the texts that go with
    the picture names an organisation; its place, dollars, grants and class are the count's."""
    o = K['by_name']
    R = K['ranked']

    def pl(n):
        return o[n]['place']

    def amt(n):
        return money(o[n]['drawn'])

    def gr(n):
        return plural(o[n]['grants'], 'grant', 'grants')

    def below(a, b):
        d = pl(a) - pl(b)
        return f'next after {b}' if d == 1 else f'{NUM_WORDS.get(d, d)} places below {b}'

    def roster(n):
        return f'{n} is on the roster, in {ordn(pl(n))} place by dollars.'

    by_cls = {c: sum(1 for x in R if x['cls'] == c) for c in CLASSES.values()}
    top7 = {c: sum(1 for x in R[:7] if x['cls'] == c) for c in CLASSES.values()}
    tot = money(half_up(K['total']))
    G, N = len(K['grants']), len(R)
    multi = [g for g in K['grants'] if g['n_divs'] > 1]
    last = R[-1]
    house = sorted(('The Atlantic', 'NPR', 'NBCUniversal (NBC News)', 'TED', 'WETA (producer of PBS NewsHour)', 'PBS', 'Sesame Workshop', 'StoryCorps'), key=pl)
    public = sorted(('Corporation for Public Broadcasting', 'WETA (producer of PBS NewsHour)', 'Cascade PBS (Crosscut)', 'PBS', 'PBS North Carolina',
                     'Minnesota Public Radio', 'New York Public Radio'), key=pl)
    five = ('Corporation for Public Broadcasting', 'Cascade PBS (Crosscut)', 'PBS North Carolina', 'Minnesota Public Radio', 'New York Public Radio')
    three = ('Solutions Journalism Network', 'National Newspaper Publishers Association', 'Institute for Nonprofit News')
    cls3 = {o[n]['cls'] for n in three}
    cls3_s = f'is a {next(iter(cls3)).lower()}' if len(cls3) == 1 else 'are of ' + plural(len(cls3), 'class', 'classes')
    nodiv = (f'{K["no_division"]} of the list\'s {K["list_grants"]:,} grants print no division, ' +
             ('none of them to a media organisation' if K['no_division_media'] == 0 else f'{K["no_division_media"]} of them to a media organisation'))
    F, L = 'fact', "the author's reading"
    rows = [
        ('1', 'short text', F, f'{tot} in {G} grants to {N} media organisations, by my count, is filed under the Gates Foundation\'s division "U.S. Program".', 'facts.tsv usp.usd_drawn, usp.grants and usp.organisations'),
        ('2', 'short text', F, f'Under that division {money(R[0]["drawn"])} is committed to {R[0]["name"]}, {money(R[1]["drawn"])} to {R[1]["name"]}, {money(R[2]["drawn"])} to {R[2]["name"]} and {money(R[3]["drawn"])} to {R[3]["name"]}.', 'rows.tsv places 1 to 4'),
        ('3', 'long text', F, f'The Gates Foundation publishes its own list of committed grants; the copy read here is updated {K["list_date"]}.', 'sources.tsv S1; facts.tsv list.date'),
        ('4', 'long text', F, f'Each media grant on the foundation\'s list is filed under a division; {nodiv}.', 'data/committed/grants_committed.tsv, column division'),
        ('5', 'long text', F, 'The roster is drawn from one division of the list, "U.S. Program".', 'record.tsv U.title; grants.tsv column division_as_the_list_prints_it'),
        ('6', 'long text', F, f'By my count, every media organisation with a grant filed under "U.S. Program" is on the roster: {N} of them.', f'rows.tsv: {N} rows'),
        ('7', 'long text', F, f'{N} media organisations are on the roster.', 'facts.tsv usp.organisations'),
        ('8', 'long text', F, f'{G} grants to them are filed under "U.S. Program".', 'facts.tsv usp.grants'),
        ('9', 'long text', F, f'{tot} is committed in those {G} grants, filed under "U.S. Program".', 'facts.tsv usp.usd_drawn'),
        ('10', 'long text', L, 'These are not a few scattered grants.', f'{G} grants to {N} organisations, {tot} (facts.tsv usp.grants, usp.organisations and usp.usd_drawn)'),
        ('11', 'long text', L, 'The organisations form a roster.', f'rows.tsv: {N} rows, ranked by dollars'),
        ('12', 'long text', F, f'Ranked by the dollars filed under "U.S. Program", {R[0]["name"]} comes {ordn(R[0]["place"])}, with {money(R[0]["drawn"])} in {gr(R[0]["name"])}.', 'rows.tsv place 1'),
        ('13', 'long text', F, f'By dollars, EdSource comes {ordn(pl("EdSource"))}.', f'rows.tsv place {pl("EdSource")}'),
        ('14', 'long text', F, f'By dollars, EdSurge comes {ordn(pl("EdSurge"))}.', f'rows.tsv place {pl("EdSurge")}'),
        ('15', 'long text', F, f'By dollars, The 74 comes {ordn(pl("The 74"))}.', f'rows.tsv place {pl("The 74")}'),
        ('16', 'long text', F, f'By dollars, Education Writers Association comes {ordn(pl("Education Writers Association"))}.', f'rows.tsv place {pl("Education Writers Association")}'),
        ('17', 'long text', F, f'By dollars, The Texas Tribune comes {ordn(pl("The Texas Tribune"))} and Washington Monthly {ordn(pl("Washington Monthly"))}.', f'rows.tsv places {pl("The Texas Tribune")} and {pl("Washington Monthly")}'),
        ('18', 'long text', L, 'The top of the roster is a press list of its own.', f'rows.tsv places 1 to 7: {plural(top7["News outlet"], "news outlet", "news outlets")} and {plural(top7["Journalism organisation"], "journalism organisation", "journalism organisations")}'),
        ('19', 'long text', F, f'By dollars, The Atlantic comes {ordn(pl("The Atlantic"))}.', f'rows.tsv place {pl("The Atlantic")}'),
        ('20', 'long text', F, f'By dollars, Civic News Company (Chalkbeat) comes {ordn(pl("Civic News Company (Chalkbeat)"))}.', f'rows.tsv place {pl("Civic News Company (Chalkbeat)")}'),
        ('21', 'long text', F, f'By dollars, NPR comes {ordn(pl("NPR"))}; {amt("NPR")} is committed to it under "U.S. Program".', f'rows.tsv place {pl("NPR")}'),
        ('22', 'long text', F, f'By dollars, NBCUniversal (NBC News) comes {ordn(pl("NBCUniversal (NBC News)"))}, {below("NBCUniversal (NBC News)", "NPR")}.', f'rows.tsv places {pl("NPR")} and {pl("NBCUniversal (NBC News)")}'),
        ('23', 'long text', F, f'By dollars, TED comes {ordn(pl("TED"))}, {below("TED", "NBCUniversal (NBC News)")}.', f'rows.tsv places {pl("NBCUniversal (NBC News)")} and {pl("TED")}'),
        ('24', 'long text', F, f'By dollars, WETA (producer of PBS NewsHour) comes {ordn(pl("WETA (producer of PBS NewsHour)"))}, {below("WETA (producer of PBS NewsHour)", "TED")}.', f'rows.tsv places {pl("TED")} to {pl("WETA (producer of PBS NewsHour)")}'),
        ('25', 'long text', F, f'By dollars, PBS comes {ordn(pl("PBS"))}, Sesame Workshop {ordn(pl("Sesame Workshop"))} and StoryCorps {ordn(pl("StoryCorps"))}.', f'rows.tsv places {pl("PBS")}, {pl("Sesame Workshop")} and {pl("StoryCorps")}'),
        ('26', 'long text', L, 'The household names are on the roster.', 'rows.tsv: ' + ', '.join(f'{n} {ordn(pl(n))}' for n in house)),
        ('27', 'long text', L, 'They are not at the top of it.', f'rows.tsv: the highest of them, {house[0]}, comes {ordn(pl(house[0]))}'),
        ('28', 'long text', F, f'By my count, the roster is not only news outlets: {by_cls["News outlet"]} of the {N} are news outlets, {by_cls["Journalism organisation"]} journalism organisations and {by_cls["Other media producer"]} other media producers.', 'facts.tsv usp.class; record.tsv U.legend0 to U.legend2'),
        ('29', 'long text', F, 'On the figure, a blue square marks a journalism organisation.', 'record.tsv U.legend1; build/build.py, the class colour and shape'),
        ('30', 'long text', F, roster('Solutions Journalism Network'), f'rows.tsv place {pl("Solutions Journalism Network")}'),
        ('31', 'long text', F, roster('National Newspaper Publishers Association'), f'rows.tsv place {pl("National Newspaper Publishers Association")}'),
        ('32', 'long text', F, roster('Institute for Nonprofit News'), f'rows.tsv place {pl("Institute for Nonprofit News")}'),
        ('33', 'long text', F, f'By my count, each of Solutions Journalism Network, National Newspaper Publishers Association and Institute for Nonprofit News {cls3_s}, and the figure marks each with a blue square.', 'rows.tsv places ' + ', '.join(str(pl(n)) for n in three[:2]) + f' and {pl(three[2])}, column class'),
        ('34', 'long text', F, 'News outlets and journalism organisations are both on the roster, which counts one division.', 'facts.tsv usp.class; record.tsv U.title'),
        ('35', 'long text', L, 'Public broadcasting keeps turning up on the roster.', 'rows.tsv: ' + ', '.join(f'{n} {ordn(pl(n))}' for n in public)),
        ('36', 'long text', F, roster(five[0]), f'rows.tsv place {pl(five[0])}'),
        ('37', 'long text', F, roster(five[1]), f'rows.tsv place {pl(five[1])}'),
        ('38', 'long text', F, roster(five[2]), f'rows.tsv place {pl(five[2])}'),
        ('39', 'long text', F, roster(five[3]), f'rows.tsv place {pl(five[3])}'),
        ('40', 'long text', F, roster(five[4]), f'rows.tsv place {pl(five[4])}'),
        ('41', 'long text', L, 'Public radio and public TV turn up again and again on the roster.', 'rows.tsv places ' + ', '.join(str(pl(n)) for n in five[:4]) + f' and {pl(five[4])} (the five names above)'),
        ('42', 'long text', F, f'The figure draws all {N}, from the first by dollars to the last.', f'rows.tsv: {N} rows; record.tsv U.0.name to U.{N - 1}.name'),
        ('43', 'long text', F, f'The last line is {last["name"]}, with {money(last["drawn"])} in {gr(last["name"])}.', f'rows.tsv place {N}'),
        ('44', 'long text', F, f'The figure names all {N}.', f'record.tsv U.0.name to U.{N - 1}.name'),
        ('45', 'long text', F, f'The {G} grants are on one foundation\'s list, the Gates Foundation\'s.', 'sources.tsv S1 and S2'),
        ('46', 'long text', F, 'The roster counts one division, "U.S. Program".', f'record.tsv U.title; {len(multi)} of the {G} grants list a second division, and half of the dollars of those {len(multi)} is counted here (LIMITS.md)'),
        ('47', 'long text', F, f'By dollars, {N} media organisations are on the roster, {R[0]["name"]} first and NPR {ordn(pl("NPR"))}.', f'rows.tsv places 1 and {pl("NPR")}'),
    ]
    return [{'n': n, 'from': f, 'claim': c, 'kind': k, 'rests_on': r} for n, f, k, c, r in rows]


def claim_texts(K):
    """Each sentence of claims.tsv, written again from the count."""
    return {r['n']: r['claim'] for r in claim_rows(K)}


def page_mark(P, name):
    """The class mark of a row as drawn: (colour, shape)."""
    r = next((x for x in P.rows if x['name'] == name), None)
    if r is None or not r.get('mark_styles'):
        return None, None
    st = r['mark_styles'][0]
    col = (re.search(r'background:(#[0-9A-Fa-f]{6})', st) or [None, None])[1]
    rad = (re.search(r'border-radius:([^;]+)', st) or [None, None])[1]
    shape = 'diamond' if 'rotate(45deg)' in st else 'circle' if rad == '50%' else 'square' if rad else None
    return (col.upper() if col else None), shape


BLUE = '#3A6EA5'   # the class colour of a journalism organisation (build/build.py)


def claim_facts(c, rows, P, K, facts):
    """One row of claims.tsv read against this folder's rows.tsv and the page as drawn: every name it gives is a name drawn, every
    place, amount and number of grants it gives after a name is that row's, every class it gives is the row's, every other number
    in it is a number of the folder's tables or of the count. Returns the problems, each naming its kind: a name, a place, a number,
    a class or a class mark."""
    text, bad = c['claim'], []
    by = {r['name_as_drawn']: r for r in rows}
    drawn = {x['name'] for x in P.rows}
    names = sorted(by, key=len, reverse=True)
    spans, i = [], 0
    while i < len(text):
        hit = next((n for n in names if text.startswith(n, i) and (i == 0 or not text[i - 1].isalnum()) and
                    (i + len(n) == len(text) or not text[i + len(n)].isalnum())), None)
        if hit:
            spans.append((hit, i, i + len(hit)))
            i += len(hit)
        else:
            i += 1
    for k, (n, a, b) in enumerate(spans):
        r, after, before = by[n], text[b:], text[:a]
        if n not in drawn:
            bad.append(f'a name: {n} is not drawn on the page')
        m = re.match(rf'(?: comes| is on the roster, in)? {ORD_RE}\b', after)
        if m and ord_value(m.group(1)) != int(r['place']):
            bad.append(f'a place: {n} said {m.group(1)}, rows.tsv place {r["place"]}')
        m2 = re.match(r', with (\$[\d,]+) in (\d+) grants?', after)
        if m2 and (m2.group(1) != money(int(r['usd_as_drawn'])) or m2.group(2) != r['grants_filed_under_us_program']):
            bad.append(f'a number: {n} said {m2.group(1)} in {m2.group(2)}, rows.tsv {money(int(r["usd_as_drawn"]))} in {r["grants_filed_under_us_program"]}')
        m3 = re.search(r'(\$[\d,]+) (?:is committed )?to $', before)
        if m3 and m3.group(1) != money(int(r['usd_as_drawn'])):
            bad.append(f'a number: {m3.group(1)} said for {n}, rows.tsv {money(int(r["usd_as_drawn"]))}')
        m4 = re.match(rf'(?: comes)? {ORD_RE}; (\$[\d,]+) is committed to it', after)
        if m4 and m4.group(2) != money(int(r['usd_as_drawn'])):
            bad.append(f'a number: {m4.group(2)} said for {n}, rows.tsv {money(int(r["usd_as_drawn"]))}')
        m5 = re.match(rf'(?: comes)? {ORD_RE}, (next after|\w+ places below) ', after)
        if m5 and k + 1 < len(spans):
            other = spans[k + 1][0]
            d = int(r['place']) - int(by[other]['place'])
            want = 'next after' if d == 1 else f'{NUM_WORDS.get(d, d)} places below'
            if m5.group(2) != want:
                bad.append(f'a place: {n} said {m5.group(2)} {other}, rows.tsv places {r["place"]} and {by[other]["place"]}')
    m = re.search(rf'each of (.+?) (?:is an?|are) {CLASS_RE}', text)
    if m:
        for n, a, b in spans:
            if a >= m.start(1) and b <= m.end(1) and by[n]['class'].lower() != m.group(2):
                bad.append(f'a class: {n} said {m.group(2)}, rows.tsv {by[n]["class"].lower()}')
    m = re.search(r'(\d+) of the (\d+) are news outlets, (\d+) journalism organisations and (\d+) other media producers', text)
    if m:
        got = [int(x) for x in m.groups()]
        want = [len(rows)] + [sum(1 for r in rows if r['class'] == c) for c in CLASSES.values()]
        if [got[1], got[0], got[2], got[3]] != want:
            bad.append(f'a class: the classes counted {got}, rows.tsv {want[1:]} of {want[0]}')
        legend = [P.text.get(f'U.legend{j}') for j in range(3)]
        if legend != [f'{c.lower()} ({n})' for c, n in zip(CLASSES.values(), want[1:])]:
            bad.append(f'a class: the legend drawn {legend}')
    if 'blue square' in text:
        marks = {n: page_mark(P, n) for n in (by if 'each with' not in text else [s[0] for s in spans])}
        wrong = [n for n, m in marks.items() if (by[n]['class'] == 'Journalism organisation') != (m == (BLUE, 'square'))]
        if wrong:
            bad.append(f'a class mark: drawn other than a blue square for a journalism organisation, or a blue square for another class: {wrong[:3]}')
    rest = text
    for n, a, b in sorted(spans, key=lambda s: -s[1]):
        rest = rest[:a] + ' ' * (b - a) + rest[b:]
    rest = re.sub(r'"U\.S\. Program"|Gates Foundation|\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', ' ', rest)
    left = [w for w in re.findall(r'\b[A-Z][\w\'-]*', rest) if w not in ('By', 'The', 'Ranked', 'Under', 'Each', 'On', 'News', 'Public', 'They', 'These', 'TV')]
    if left:
        bad.append(f'a name: {" ".join(left)!r} is not a name drawn on the roster')
    known = {int(x) for r in rows for x in (r['place'], r['grants_filed_under_us_program'], r['usd_as_drawn'])}
    known |= {int(x) for f in facts for x in re.findall(r'\d+', f['value'])}
    known |= {K['list_grants'], K['no_division'], K['no_division_media'], len([g for g in K['grants'] if g['n_divs'] > 1])}
    for x in re.findall(r'\$?[\d,]*\d', rest):
        if int(x.replace('$', '').replace(',', '')) not in known:
            bad.append(f'a number: {x} is no number of the folder\'s tables or of the count')
    return bad


def claim_tests(K):
    """The claims that contain one of the words: the test behind each, over the whole count."""
    R = K['ranked']
    o = K['by_name']
    three = ('Solutions Journalism Network', 'National Newspaper Publishers Association', 'Institute for Nonprofit News')

    def first(K, P):
        return R[0]['usd'] > max(x['usd'] for x in R[1:]) and P.rows[0]['name'] == R[0]['name'], f'{R[0]["name"]} above each of the other {len(R) - 1}, drawn first'

    def last(K, P):
        return R[-1]['usd'] < min(x['usd'] for x in R[:-1]) and P.rows[-1]['name'] == R[-1]['name'], f'{R[-1]["name"]} below each of the other {len(R) - 1}, drawn last'

    def all_drawn(K, P):
        names = [r['name'] for r in P.rows]
        return names == [x['name'].replace('\u2019', "'") for x in R] and len(set(names)) == len(R), f'{len(names)} names drawn, the {len(R)} of the count in its order'

    return {
        '4': (lambda K, P: (K['no_division_media'] == 0 and all(g['divs'] for g in K['grants']), f'{K["no_division"]} of {K["list_grants"]} grants print no division, {K["no_division_media"]} of them to a media organisation')),
        '6': t_every_largest_first,
        '12': first,
        '28': (lambda K, P: (len({x['cls'] for x in R}) == 3 and sum(1 for x in R if x['cls'] == 'News outlet') < len(R), f'{sum(1 for x in R if x["cls"] != "News outlet")} of {len(R)} not news outlets')),
        '33': (lambda K, P: (all(o[n]['cls'] == 'Journalism organisation' and page_mark(P, n) == (BLUE, 'square') for n in three), 'each of the three a journalism organisation, drawn with a blue square')),
        '42': (lambda K, P: (all_drawn(K, P)[0] and first(K, P)[0] and last(K, P)[0], all_drawn(K, P)[1])),
        '43': last,
        '44': all_drawn,
        '47': (lambda K, P: (first(K, P)[0] and sum(1 for x in R if x['usd'] > o['NPR']['usd']) == o['NPR']['place'] - 1 and len(P.rows) == len(R),
                             f'{sum(1 for x in R if x["usd"] > o["NPR"]["usd"])} organisations above NPR, {len(R)} drawn')),
    }


CLAIM_COLUMNS = ('n', 'from', 'claim', 'kind', 'rests_on')


def run_test(fn, K, P):
    """A test that stops on an error counts as not met."""
    try:
        return fn(K, P)
    except Exception as e:  # noqa: BLE001
        return False, f'the test stopped: {type(e).__name__}: {e}'


def check_sentences(K, P, record, claims, limits_text, fig=None):
    """Check 5: every sentence with one of the words is tested, and every test is met; every row of claims.tsv is read against this
    folder's rows.tsv and the page (claim_facts)."""
    bad, n = [], 0
    rows, facts = read_plain((fig or FIG) / 'rows.tsv'), read_plain((fig or FIG) / 'facts.tsv')
    for c in claims:
        n += 1
        bad += [f'claims.tsv {c["n"]}: {b}' for b in claim_facts(c, rows, P, K, facts)]
    ft = figure_tests()
    for rid, r in record.items():
        for s in sentences(r['text']):
            if WORDS.search(s) and rid not in ft:
                bad.append(f'figure {rid}: a sentence with no test: {s!r}')
    for rid, fn in ft.items():
        ok, what = run_test(fn, K, P)
        n += 1
        if not ok:
            bad.append(f'figure {rid} is not true of the count: {what}')
    ct = claim_tests(K)
    for c in claims:
        for col in ('claim', 'rests_on'):
            if WORDS.search(c.get(col) or '') and c['n'] not in ct:
                bad.append(f'claims.tsv {c["n"]}: a sentence with no test: {c[col]!r}')
    for k, fn in ct.items():
        ok, what = run_test(fn, K, P)
        n += 1
        if not ok:
            bad.append(f'claims.tsv {k} is not true of the count: {what}')
    fig_sentences = {s for r in record.values() for s in sentences(r['text'])}
    L = limits_sentences(K)
    want = {s for s, _ in L.values()}
    found = set()
    for line in limits_text.splitlines():
        if not line.startswith('- '):
            continue
        for s in sentences(line[2:]):
            if s in fig_sentences:
                continue                                  # a sentence of the figure, quoted: tested as the figure's
            if s in want:
                found.add(s)
            elif WORDS.search(s):
                bad.append(f'LIMITS.md: a sentence with no test: {s!r}')
    for key, (s, fn) in L.items():
        if s not in found:
            bad.append(f'LIMITS.md: the sentence {key} is not there as the count writes it: {s!r}')
            continue
        ok, what = run_test(fn, K, P)
        n += 1
        if not ok:
            bad.append(f'LIMITS.md {key} is not true of the count: {what}')
    return bad, n


def diff_kind(got, want):
    """The kind of the first word where two sentences differ: a number, a place, a class or a name."""
    g, w = re.findall(r"\S+", got or ''), re.findall(r"\S+", want or '')
    k = next((i for i, (x, y) in enumerate(zip(g, w)) if x != y), min(len(g), len(w)))
    x = (g[k] if k < len(g) else '') + ' ' + (w[k] if k < len(w) else '')
    ctx = ' '.join(g[max(0, k - 1):k + 2]) + ' ' + ' '.join(w[max(0, k - 1):k + 2])
    if re.search(ORD_RE + r'\b', x) and not re.search(r'\$', x):
        return 'a place'
    if re.search(r'\d', x):
        return 'a number'
    if re.search(r'news|journalism|media|outlets?\b|organisations?\b|producers?\b', ctx) and not re.search(r'[A-Z]', x):
        return 'a class'
    return 'a name'


def check_claims(K, claims):
    """Check 6: every row of claims.tsv (n, from, claim, kind, rests_on) is the row the count writes, word for word; a difference is
    reported with its kind."""
    want = {r['n']: r for r in claim_rows(K)}
    bad = []
    for c in claims:
        w = want.get(c['n'])
        if w is None:
            bad.append(f'claims.tsv {c["n"]}: no such row in the count')
            continue
        for col in CLAIM_COLUMNS:
            if c.get(col) != w[col]:
                bad.append(f'claims.tsv {c["n"]}, {col}: {diff_kind(c.get(col), w[col])} differs: {c.get(col)!r}; written again from the count: {w[col]!r}')
    if [c['n'] for c in claims] != list(want):
        bad.append(f'claims.tsv has {len(claims)} rows, the count writes {len(want)}')
    return bad


# ---------------------------------------------------------------------------------------------------------------- the run
def run(cmd):
    p = subprocess.run([sys.executable, '-I', '-B'] + [str(c) for c in cmd], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def first_diff(a, b):
    la, lb = Path(a).read_text(encoding='utf-8').splitlines(), Path(b).read_text(encoding='utf-8').splitlines()
    for i, (x, y) in enumerate(zip(la, lb), start=1):
        if x != y:
            return f'line {i}'
    return f'line {min(len(la), len(lb)) + 1}'


def checks(out, fig=FIG, data=DATA, page_file=None, quiet=False):
    """The six checks; returns {check number: list of problems}, printing one line each unless quiet."""
    say = (lambda s: None) if quiet else print
    res = {}
    rc, msg = run([fig / 'derive.py', '--out', out / 'derive', '--data', data])
    diffs = [] if rc == 0 else [f'derive.py stopped: {msg[-300:]}']
    if rc == 0:
        diffs = [f'{t} differs at {first_diff(out / "derive" / t, fig / t)}' for t in TABLES if (out / 'derive' / t).read_bytes() != (fig / t).read_bytes()]
    res[1] = diffs
    say('tables: ' + ('grants.tsv, rows.tsv, divisions.tsv, facts.tsv and record.tsv rebuilt from data/committed/: the same bytes as this folder\'s' if not diffs else 'differ: ' + '; '.join(diffs)))
    rc, msg = run([fig / 'build' / 'build.py', '--out', out / 'page', '--page-only', '--record', fig / 'record.tsv'])
    want = (fig / 'expected' / 'page.sha256').read_text(encoding='utf-8').split()[0]
    got = hashlib.sha256((out / 'page' / 'figure.html').read_bytes()).hexdigest() if rc == 0 else None
    res[2] = [] if got == want else [f'page sha256 {got} (build.py: {msg[-200:]}), expected {want}']
    say('page: ' + ('figure.html has the sha256 in expected/page.sha256' if not res[2] else 'differs: ' + res[2][0]))
    record = {r['id']: r for r in read_plain(fig / 'record.tsv')}
    els = read_plain(fig / 'elements.tsv')
    bad = [] if [e['element_id'] for e in els] == list(record) else ['elements.tsv and record.tsv list other ids or another order']
    bad += [f'{e["element_id"]}: drawn {e["text_as_drawn"]!r}, record {record.get(e["element_id"], {}).get("text")!r}' for e in els
            if record.get(e['element_id'], {}).get('text') != e['text_as_drawn']]
    res[3] = bad
    say(f'elements: {len(els)} elements in elements.tsv, each the text of its row of record.tsv' if not bad else 'elements: differ: ' + '; '.join(bad[:5]))
    K = count(data)
    page_path = page_file or (out / 'page' / 'figure.html')
    if not Path(page_path).exists():
        for k, name in ((4, 'as drawn'), (5, 'sentences'), (6, 'claims')):
            res[k] = ['no page to read']
            say(f'{name}: not made: no page to read')
        return res
    bad, n_ok, P = check_drawn(page_path, K)
    res[4] = bad
    say((f'as drawn: {n_ok["names"]} names, {n_ok["marks"]} class marks, {n_ok["grants"]} grant counts, {n_ok["amounts"]} amounts and {n_ok["bars"]} bars '
         f'on the page equal this script\'s own count from data/committed/, and so do the title\'s three numbers and the legend\'s three counts')
        if not bad else 'as drawn: differ: ' + '; '.join(bad[:5]))
    claims = read_plain(fig / 'claims.tsv')
    bad, n = check_sentences(K, P, {e['element_id']: {'text': P.text.get(e['element_id'], '')} for e in els}, claims, (fig / 'LIMITS.md').read_text(encoding='utf-8'), fig=fig)
    res[5] = bad
    say(f'sentences: {n} tests of the sentences of the figure, claims.tsv and LIMITS.md, among them every sentence there that contains every, everything, only, none, most, largest, first, all, each or last tested against the count, and every row of claims.tsv read at rows.tsv and the page: all true'
        if not bad else 'sentences: ' + '; '.join(bad[:5]))
    bad = check_claims(K, claims)
    res[6] = bad
    say(f'claims: {len(claims)} of {len(claims)} rows of claims.tsv (claim, kind and rests_on) written again from the count, word for word' if not bad else 'claims: differ: ' + '; '.join(bad[:5]))
    return res


def self_test(out):
    """Planted faults, each in a copy; returns the number not caught."""
    missed = 0
    # 1. the list: one EdSurge grant filed under the division raised by $1,000,000 in a copy of data/committed/
    d = out / 'fault1_data'
    shutil.copytree(DATA, d)
    K = count(DATA)
    gid = next(g['id'] for g in K['grants'] if g['org'] == 'EdSurge' and g['n_divs'] == 1)
    with open(DATA / 'grants_committed.tsv', newline='', encoding='utf-8') as fh:
        rows = list(csv.reader(fh, delimiter='\t'))
    i_amt = rows[0].index('amount_usd')
    for r in rows[1:]:
        if r[0] == gid:
            r[i_amt] = str(int(r[i_amt]) + 1_000_000)
    with open(d / 'grants_committed.tsv', 'w', newline='', encoding='utf-8') as fh:
        csv.writer(fh, delimiter='\t', lineterminator='\n').writerows(rows)
    res = checks(out / 'fault1_run', data=d, quiet=True)
    got = None
    if (out / 'fault1_run' / 'derive' / 'record.tsv').exists():
        rec = {r['id']: r['text'] for r in read_plain(out / 'fault1_run' / 'derive' / 'record.tsv')}
        i = next((k.split('.')[1] for k, v in rec.items() if k.endswith('.name') and v == 'EdSurge'), None)
        got = rec.get(f'U.{i}.usd') if i is not None else None
    caught = bool(res[1]) and got is not None and got != money(K['by_name']['EdSurge']['drawn'])
    print(f'self-test: one EdSurge grant ({gid}) raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: the drawn amount of EdSurge '
          f'reads {got} against {money(K["by_name"]["EdSurge"]["drawn"])}: ' + ('the changed copy is caught by check (1)' if caught else 'NOT CAUGHT'))
    missed += not caught
    # 2 to 6. the page: a name, a class mark, an amount, a bar and the order, each changed in a copy of the page
    page = (out / 'page' / 'figure.html').read_text(encoding='utf-8')
    faults = [
        ('a name changed (Education Week drawn as Education Weekly)', 'data-el="U.0.name" style="">Education Week<', 'data-el="U.0.name" style="">Education Weekly<', 4),
        ('a class mark changed (EdSource drawn with the journalism organisation mark)', None, None, 4),
        ('an amount changed (EdSurge drawn as $6,022,359)', '>$6,022,358<', '>$6,022,359<', 4),
        ('a bar drawn 10% short (The 74)', None, None, 4),
        ('two rows swapped (places 2 and 3 drawn in each other\'s order)', None, None, 5),
    ]
    for k, (what, a, b, chk) in enumerate(faults, start=2):
        p = page
        if k == 3:
            seg = p.split('data-el="U.1.place"')[1].split('data-el="U.1.name"')[0]
            p = p.replace(seg, seg.replace('#C96442', '#3A6EA5'), 1)
        elif k == 5:
            seg = p.split('data-el="U.3.grants"')[1].split('data-el="U.3.usd"')[0]
            w = re.search(r'width:([0-9.]+)px', seg).group(1)
            p = p.replace(seg, seg.replace(f'width:{w}px', f'width:{float(w) * 0.9:.2f}px'), 1)
        elif k == 6:
            rows_ = re.findall(r'<div class="rr">.*?</div>', p)
            r1 = rows_[1].replace('>2<', '>3<', 1)
            r2 = rows_[2].replace('>3<', '>2<', 1)
            p = p.replace(rows_[1] + rows_[2], r2 + r1, 1)
        else:
            p = p.replace(a, b, 1)
        if p == page:
            print(f'self-test: {what}: the fault could not be planted: NOT CAUGHT')
            missed += 1
            continue
        f = out / f'fault{k}_page.html'
        f.write_text(p, encoding='utf-8')
        K = count(DATA)
        if chk == 4:
            bad, _, _ = check_drawn(f, K)
        else:
            _, _, P = check_drawn(f, K)
            bad = [] if t_every_largest_first(K, P)[0] else ['largest first is not true of the rows as drawn']
        print(f'self-test: {what}: ' + (f'refused by check ({chk}): {bad[0]}' if bad else 'NOT CAUGHT'))
        missed += not bad
    # 7, 9 and 10. LIMITS.md, in a copy of the folder: a sentence with "every" that no test covers; a count of names changed; an amount changed
    def limits_fault(k, what, change):
        fc = out / f'fault{k}_folder'
        shutil.copytree(FIG, fc)
        before = (fc / 'LIMITS.md').read_text(encoding='utf-8')
        after = change(before)
        (fc / 'LIMITS.md').write_text(after, encoding='utf-8')
        K = count(DATA)
        _, _, P = check_drawn(out / 'page' / 'figure.html', K)
        els = read_plain(fc / 'elements.tsv')
        bad, _ = check_sentences(K, P, {e['element_id']: {'text': P.text.get(e['element_id'], '')} for e in els}, read_plain(fc / 'claims.tsv'), after)
        bad = bad if after != before else []
        print(f'self-test: {what}: ' + (f'refused by check (5): {bad[0][:160]}' if bad else 'NOT CAUGHT'))
        return not bad

    missed += limits_fault(7, 'a sentence with "every" and no test added to a copy of LIMITS.md', lambda t: t + '- Every organisation drawn is a news outlet.\n')
    # 8, 11, 12 and 13. claims.tsv, in a copy of the folder: a place, a number, a name and a class changed; check 5 (each row read at
    # rows.tsv and the page) and check 6 (each row written again from the count) must both refuse the copy, each naming the kind
    def claims_fault(k, what, n, a, b, kind):
        fc = out / f'fault{k}_folder'
        shutil.copytree(FIG, fc)
        p = fc / 'claims.tsv'
        lines = p.read_text(encoding='utf-8').split('\n')
        i = next(j for j, l in enumerate(lines) if l.startswith(n + '\t'))
        lines[i] = lines[i].replace(a, b, 1)
        p.write_text('\n'.join(lines), encoding='utf-8')
        K = count(DATA)
        _, _, P = check_drawn(out / 'page' / 'figure.html', K)
        els = read_plain(fc / 'elements.tsv')
        claims = read_plain(p)
        b5, _ = check_sentences(K, P, {e['element_id']: {'text': P.text.get(e['element_id'], '')} for e in els}, claims,
                                (fc / 'LIMITS.md').read_text(encoding='utf-8'), fig=fc)
        b6 = check_claims(K, claims)
        b5 = [x for x in b5 if x.startswith(f'claims.tsv {n}: {kind}')]
        b6 = [x for x in b6 if x.startswith(f'claims.tsv {n}, claim: {kind} differs')]
        ok = bool(b5) and bool(b6) and claims[int(n) - 1]['claim'] != read_plain(FIG / 'claims.tsv')[int(n) - 1]['claim']
        print(f'self-test: {what} in a copy of claims.tsv: ' + (f'refused by check (5) and check (6) as {kind}: {b5[0][:150]}' if ok else 'NOT CAUGHT'))
        return not ok

    missed += claims_fault(8, "NPR's place changed from 15th to 14th", '21', '15th', '14th', 'a place')
    missed += limits_fault(9, 'the names drawn that are not the name the list prints counted as 36 in a copy of LIMITS.md',
                           lambda t: t.replace('37 of the 53 names drawn', '36 of the 53 names drawn', 1))
    missed += limits_fault(10, 'the dollars counted under the other division changed by 50 cents in a copy of LIMITS.md',
                           lambda t: t.replace('$7,463,134.50 of that', '$7,463,134.00 of that', 1))
    missed += claims_fault(11, "NPR's dollars changed from $1,291,000 to $1,291,001", '21', '$1,291,000', '$1,291,001', 'a number')
    missed += claims_fault(12, 'a name changed (Solutions Journalism Network written Solutions Journalism Networks)', '30', 'Solutions Journalism Network is', 'Solutions Journalism Networks is', 'a name')
    missed += claims_fault(13, 'a class changed (the three called news outlets, not journalism organisations)', '33', 'is a journalism organisation,', 'is a news outlet,', 'a class')
    return missed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='a new folder')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists; give a new folder')
    out.mkdir(parents=True)
    res = checks(out)
    ok = not any(res.values())
    if a.self_test:
        if not ok:
            print('NOT REPRODUCED')
            sys.exit(1)
        missed = self_test(out)
        if missed:
            print(f'SELF-TEST FAILED: {missed} planted faults not caught')
            sys.exit(3)
        print('NOT REPRODUCED')
        sys.exit(1)
    print('REPRODUCED' if ok else 'NOT REPRODUCED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
