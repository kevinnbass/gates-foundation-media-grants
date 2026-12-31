"""Checks the sums, the words, the page and all pixels. --papers FOLDER finds every quotation in its saved document and counts the foundation's whole list again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
need, table = draw_card.need, draw_card.table
NAME, GRANT, SUM, TOTAL = 'The Associated Press', 'INV-004582', 2152723, (1, 2152723)
HEAD = '# Gates committed $2.2 million to the AP, partly "to amplify" scientists and experts'


def extra(papers):
    text = read(papers/'ap_support.html')
    need('Gates Foundation' in text[text.index('Current philanthropic supporters'):], 'AP does not name the foundation')


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    s = p.read_text(encoding='utf-8')
    if p.suffix == '.json':
        s = json.loads(s)['description']
    s = re.sub(r'(?s)<(script|style).*?</\1>', ' ', s)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', s)).split())


def check(args):
    G, Q, S = table('grants'), table('the_words'), table('../sources')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(HEAD) and len(alt) < 1000, 'headline or ALT')
    need((len(G), sum(int(r['dollars committed']) for r in G)) == TOTAL, 'grants of '+NAME)
    main = [r for r in G if r['grant'] == GRANT]
    need(len(main) == 1 and int(main[0]['dollars committed']) == SUM and f'${SUM:,}' in page and f'${SUM:,}' in draw_card.UNDER, 'the sum')
    for r in G:
        need(f"${int(r['dollars committed']):,}" in page and r['address'] in page and r['exact purpose'] in page, 'grant not on the page: '+r['grant'])
    said = {r['exact words'] for r in Q}
    need(set(re.findall(r'(?m)^> (.+)$', page)) == said, 'quotations of page and table differ')
    need({r['key']: r['exact words'] for r in Q}['grant'] == main[0]['exact purpose'], 'purpose')
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in Q:
            text = read(args.papers/r['file'])
            need(r['exact words'] in text and r['exact words']+'zz' not in text, 'not in its document: '+r['exact words'][:60])
        extra(args.papers)
        with (args.papers/'grants.csv').open(encoding='utf-8-sig', newline='') as f:
            need('15 December, 2026' in next(f), 'the day of the list')
            L = [r for r in csv.DictReader(f) if r['GRANTEE'] == NAME]
        need({(r['GRANT ID'], r['DATE COMMITTED'], r['DURATION (MONTHS)'], r['AMOUNT COMMITTED'], r['PURPOSE']) for r in L}
             == {(r['grant'], r['committed in'], r['months'], r['dollars committed'], r['exact purpose']) for r in G}, 'the list has other grants')
        print('Every quotation stands in its document. The whole list has the same grants.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print(f'{NAME}: {len(G)} grants, ${TOTAL[1]:,}; the one on the card ${SUM:,}.')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL, '+str(exc))
