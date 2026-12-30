"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document, reads the tax returns and counts the whole list again."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
need = draw_card.need
LIST = 'gates_committed_grants_updated_20261215.csv'
HEAD = '# Gates committed $10.1 million to "cultivate influencers" in U.S. agriculture\n\n!['


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', ' ', s)))
    for a, b in (('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s)


def read(p):
    if p.suffix == '.pdf':
        return clean(subprocess.run(['pdftotext', str(p), '-'], capture_output=True, check=True).stdout.decode())
    return clean(p.read_text(encoding='utf-8-sig'))


def check(args):
    G, C, R, Q = [draw_card.table(n) for n in ('the_eight_grants', 'counted_in_the_whole_list', 'four_tax_returns', 'quotations')]
    c = {r['what']: (int(r['grants']), int(r['dollars committed'])) for r in C}
    add = lambda h: (len(h), sum(int(r['dollars committed']) for r in h))
    need(add(G) == c['Farm Journal Foundation'] == c['Farm Journal Foundation, counted a second way'] == (8, 17130967), 'the eight grants')
    need(add([r for r in G if 'cultivate influencers' in r['exact purpose']]) == add([r for r in G if r['cultivate influencers'] == 'yes']) == c['"cultivate influencers"'] == (3, 10126499), 'the three grants')
    need(c['CGIAR System Organization'] == (38, 161921961) and c['zebra quartz'] == (0, 0) and c['influencer or influencers'][0]-3 == 34, 'the whole list')
    need(len(R) == 4 and {(r['farmer ambassadors'], r['meetings in Washington'], r['meetings in home states']) for r in R} == {('25', '80', '4')}, 'the four returns')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(HEAD) and len(alt) < 1000, 'headline or ALT')
    for r in G:
        need(r['exact purpose'] in page and r['address'] in page and f"${int(r['dollars committed']):,}" in page, 'grant not on the page: '+r['grant'])
    need(all(f"{int(r['grants']):,} | ${int(r['dollars committed']):,} |" in page for r in C), 'count not on the page')
    said = ' '.join(r['exact words'] for r in Q)+' '+' '.join(r['exact purpose'] for r in G)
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
        X = {f: read(args.papers/f) for f in {r['file'] for r in Q}}
        for r in Q:
            need(r['exact words'] in X[r['file']] and r['exact words']+'zz' not in X[r['file']], 'not in its document: '+r['exact words'][:60])
        need('over 130 meetings' in X['impact_2025.pdf'], 'the report on its meetings')
        for r in R:
            s = read(args.papers/(r['file at the IRS']+'.xml'))
            need(all(re.search(k, s) for k in (f"AMBASSADORS MANAGED: {r['farmer ambassadors']} ", f"IN WASHINGTON,? D\\.C\\.: {r['meetings in Washington']} ", f"IN HOME STATES: {r['meetings in home states']} ", 'FOR THIS WORK: '+r['primary funding partner'])), 'the return for '+r['return for'])
        for f in ('farmer-ambassadors.html', 'farmers-share-perspectives-policymakers.html'):
            raw = (args.papers/f).read_text(encoding='utf-8')
            need('gates' not in clean(raw).lower() and 'Gates' not in raw and 'Farm Journal Foundation' in raw, 'the name Gates in '+f)
        with (args.papers/LIST).open(encoding='utf-8-sig', newline='') as f:
            need('15 December, 2026' in next(f), 'the day of the list')
            L = list(csv.DictReader(f))
        tot = lambda h: (len(h), sum(int(r['AMOUNT COMMITTED']) for r in h))
        rules = {'all grants on the list': lambda r: True, 'Farm Journal Foundation': lambda r: r['GRANTEE'] == 'Farm Journal Foundation',
                 'Farm Journal Foundation, counted a second way': lambda r: 'farmjournal' in r['GRANTEE WEBSITE'].lower(),
                 '"cultivate influencers"': lambda r: 'cultivate influencers' in r['PURPOSE'].lower(),
                 'influencer or influencers': lambda r: re.search(r'\binfluencers?\b', r['PURPOSE'], re.I),
                 'CGIAR System Organization': lambda r: r['GRANTEE'] == 'CGIAR System Organization',
                 'zebra quartz': lambda r: 'zebra quartz' in r['PURPOSE'].lower()}
        need(set(rules) == set(c) and all(tot([r for r in L if rules[k](r)]) == c[k] for k in c), 'the whole list, counted again')
        by = {r['GRANT ID']: r for r in L}
        for r in G:
            z = by[r['grant']]
            need((z['PURPOSE'], z['AMOUNT COMMITTED'], z['DATE COMMITTED']) == (r['exact purpose'], r['dollars committed'], r['committed in']), 'not as in the list: '+r['grant'])
            s = read(args.papers/(r['grant'].lower()+'.html'))
            need(r['exact purpose'] in s and f"${int(r['dollars committed']):,}" in s, 'not as on its own page: '+r['grant'])
        print(len(Q), 'quotations found, eight grant pages and four tax returns read,', f'{len(L):,}', 'grants counted again.')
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
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL — '+str(exc))
