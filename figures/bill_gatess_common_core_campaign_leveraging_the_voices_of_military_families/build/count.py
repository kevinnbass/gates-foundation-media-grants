"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the whole list and the tax return again."""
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
LIST, RETURN = 'gates_committed_grants_updated_20261215.csv', '201823129349101057.xml'
HEAD = '# Bill Gates\'s Common Core campaign: "leveraging the voices" of military families\n\n!['
LABEL = 'GLOBAL HEALTH AND DEVELOPMENT PUBLIC AWARENESS AND ANALYSIS'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    s = re.sub(r'(?s)<(script|style).*?</\1>', ' ', p.read_text(encoding='utf-8-sig'))
    s = html.unescape(re.sub('<[^>]+>', ' ', s)).replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s)


def check(args):
    G, C, Q = [draw_card.table(n) for n in ('six_grants_to_two_groups', 'counted_in_the_whole_list', 'quotations')]
    c = {r['what']: (int(r['grants']), int(r['dollars'])) for r in C}
    add = lambda h: (len(h), sum(int(r['dollars committed']) for r in h))
    four = [r for r in G if r['military families in it'] == 'yes']
    need(add(four) == c['military families'] == (4, 1711205), 'the four grants')
    need(add(G) == c['both groups, counted a second way'] == tuple(map(sum, zip(c['Military Child Education Coalition'], c['National Military Family Association']))), 'the six grants')
    need([r['Common Core in it'] for r in four] == ['yes' if 'Common Core' in r['exact purpose'] else 'no' for r in four] == ['yes', 'yes', 'yes', 'no'], 'Common Core')
    need(c['zebra quartz'] == (0, 0), 'the control')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(HEAD) and len(alt) < 1100 and '$1,711,205' in page, 'headline, sum or ALT')
    for r in G:
        need(r['exact purpose'] in page and r['address'] in page and f"${int(r['dollars committed']):,}" in page, 'grant not on the page: '+r['grant'])
    need(all(f"{int(r['grants']):,} | ${int(r['dollars']):,} |" in page for r in C), 'count not on the page')
    said = {r['exact words'] for r in Q}
    need(set(re.findall(r'(?m)^> (.+)$', page)) <= said and all(r['exact words'] in page for r in Q), 'quotations of page and table differ')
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
        with (args.papers/LIST).open(encoding='utf-8-sig', newline='') as f:
            need('15 December, 2026' in next(f), 'the day of the list')
            L = list(csv.DictReader(f))
        has = lambda *w: lambda r: any(k in r['PURPOSE'].lower() for k in w)
        rules = {'all grants on the list': lambda r: True,
                 'military families': has('military family', 'military families', 'military leaders and families', 'military-connected'),
                 'Military Child Education Coalition': lambda r: r['GRANTEE'] == 'Military Child Education Coalition',
                 'National Military Family Association': lambda r: 'National Military Family Association' in r['GRANTEE'],
                 'both groups, counted a second way': lambda r: any(k in r['GRANTEE WEBSITE'].lower() for k in ('militarychild.org', 'militaryfamily.org')),
                 'leverage the voices': has('leverage the voices', 'leveraging the voices'),
                 'leverage': lambda r: {'leverage', 'leveraging'} & set(re.findall(r'\w+', r['PURPOSE'].lower())),
                 'Common Core': has('common core'), 'zebra quartz': has('zebra quartz')}
        for k, rule in rules.items():
            h = [int(r['AMOUNT COMMITTED']) for r in L if rule(r)]
            need((len(h), sum(h)) == c[k], 'counted again: '+k)
        by = {r['GRANT ID']: r for r in L}
        for r in G:
            z = by[r['grant']]
            need((z['PURPOSE'], z['AMOUNT COMMITTED'], z['DATE COMMITTED'], z['GRANTEE']) == (r['exact purpose'], r['dollars committed'], r['committed in'], r['to']), 'not as in the list: '+r['grant'])
        for r in four:
            s = read(args.papers/(r['grant'].lower()+'.html'))
            need(r['exact purpose'] in s and f"${int(r['dollars committed']):,}" in s, 'not as on its own page: '+r['grant'])
        paid = re.findall(r'(?s)<GrantOrContributionPdDurYrGrp>(.*?)</GrantOrContributionPdDurYrGrp>', (args.papers/RETURN).read_text(encoding='utf-8-sig'))
        amt = lambda h: (len(h), sum(int(re.search(r'<Amt>(\d+)<', z)[1]) for z in h))
        under = [z for z in paid if f'>{LABEL}<' in z]
        need(amt(paid) == c['all payments in the tax return'] and amt(under) == c['payments under the label'], 'the tax return, counted again')
        need(amt([z for z in under if 'NATIONAL MILITARY FAMILY ASSN' in z]) == (1, 499602), 'the row of the tax return')
        print(len(Q), 'quotations found, four grant pages read,', f'{len(L):,} grants and {len(paid):,} payments counted again.')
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
