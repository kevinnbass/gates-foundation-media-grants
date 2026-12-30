"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the whole list again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
need = draw_card.need
LIST = 'gates_committed_grants_updated_20261215.csv'
HEAD = '# Bill Gates\'s foundation funded "an authentic, alternate teacher voice"\n\n!['
UNIONS = ('The NEA Foundation for the Improvement of Education', 'American Federation Of Teachers Educational Foundation')


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style).*?</\1>', ' ', s)))
    for a, b in (('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s)


def check(args):
    G, U, C, Q = [draw_card.table(n) for n in ('the_fourteen_grants', 'the_unions_charities', 'counted_in_the_whole_list', 'quotations')]
    c = {r['what']: (int(r['grants']), int(r['dollars committed'])) for r in C}
    add = lambda h: (len(h), sum(int(r['dollars committed']) for r in h))
    need(add(G[:1]) == c['"alternate teacher voice"'] == (1, 160950), 'the first grant')
    need(add(G[1:]) == c['Educators for Excellence'] == c['Educators for Excellence, counted a second way'] == (13, 15178645), 'the 13 grants')
    need(add(U) == c["the charities of the two big teachers' unions"] == c['the same charities, counted a second way'] == (18, 20417309), 'the charities of the unions')
    need(c['zebra quartz'] == (0, 0), 'the control')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(HEAD) and len(alt) < 1000, 'headline or ALT')
    for r in G:
        need(f"({r['address']}) | ${int(r['dollars committed']):,} | \"{r['exact purpose']}\" |" in page, 'grant not on the page: '+r['grant'])
    for r in C:
        need(f"| {r['what']} | {r['rule']} | {int(r['grants']):,} | ${int(r['dollars committed']):,} |" in page, 'count not on the page: '+r['what'])
    for r in Q:
        need(f"\"{r['exact words']}\" | {r['day']} |" in page, 'quotation not on the page: '+r['key'])
    said = {r['exact words'] for r in Q}
    for q in re.findall(r'(?m)^> (.+)$', page):
        need(q in said, 'on the page and not in the table: '+q[:70])
    S = draw_card.table('../sources')
    need({r['file'] for r in Q} <= {r['file'] for r in S}, 'a document is missing in sources.tsv')
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        X = {f: clean((args.papers/f).read_text(encoding='utf-8-sig')) for f in {r['file'] for r in Q}}
        for r in Q:
            need(r['exact words'] in X[r['file']] and r['exact words']+'zz' not in X[r['file']], 'not in its document: '+r['key'])
            if r['document'].startswith('grant '):
                g = next(g for g in G if g['grant'] == r['document'][6:])
                need(f"${int(g['dollars committed']):,}" in X[r['file']] and r['exact words'] == g['exact purpose'], 'not as on its own page: '+g['grant'])
        with (args.papers/LIST).open(encoding='utf-8-sig', newline='') as f:
            need('15 December, 2026' in next(f), 'the day of the list')
            L = list(csv.DictReader(f))
        tot = lambda h: (len(h), sum(int(r['AMOUNT COMMITTED']) for r in h))
        web = lambda r, *k: any(x in r['GRANTEE WEBSITE'].lower() for x in k)
        rules = {'all grants on the list': lambda r: True, '"alternate teacher voice"': lambda r: 'alternate teacher voice' in r['PURPOSE'].lower(),
                 'Educators for Excellence': lambda r: r['GRANTEE'] == 'Educators for Excellence Inc',
                 'Educators for Excellence, counted a second way': lambda r: web(r, 'educators4excellence.org'),
                 "the charities of the two big teachers' unions": lambda r: r['GRANTEE'] in UNIONS,
                 'the same charities, counted a second way': lambda r: web(r, 'neafoundation.org', 'www.aft.org'),
                 'of these, the NEA Foundation': lambda r: r['GRANTEE'] == UNIONS[0], "of these, the AFT's Educational Foundation": lambda r: r['GRANTEE'] == UNIONS[1],
                 '"teacher voice" or "voice of (classroom) teachers"': lambda r: re.search(r'\bteacher voice\b|\bvoice of (classroom )?teachers\b', re.sub('[“”]', '', r['PURPOSE']), re.I),
                 'zebra quartz': lambda r: 'zebra quartz' in r['PURPOSE'].lower()}
        need(set(rules) == set(c) and all(tot([r for r in L if rules[k](r)]) == c[k] for k in c), 'the whole list, counted again')
        by = {r['GRANT ID']: r for r in L}
        for r in G+U:
            z = by[r['grant']]
            need((html.unescape(z['PURPOSE']), z['AMOUNT COMMITTED'], z['DATE COMMITTED'], z['GRANTEE']) == (r['exact purpose'], r['dollars committed'], r['committed in'], r['grantee']), 'not as in the list: '+r['grant'])
        print(len(Q), 'quotations found,', len(G+U), 'grants compared,', f'{len(L):,}', 'grants counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for f, im in draw_card.pictures():
        with Image.open(ROOT/f) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+f)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError, StopIteration) as exc:
        print('count: FAIL, '+str(exc))
        sys.exit(1)
