"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts again."""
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


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s)


def check(args):
    G, K, M, Q = [draw_card.table(n) for n in ('four_groups', 'every_tips_page', 'gates_grants_to_the_lab', 'quotations')]
    total = sum(int(r['dollars committed']) for r in M)
    need([int(r['percent, study page 4']) for r in G] == [30, 29, 21, 20], 'the four shares')
    need(len(M) == 4 and total == 12957659, 'the four grants')
    need(len(K) == 8, 'eight tips pages')
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith('# A Gates-funded study has a name for you: "Don\'t Tread on Me"\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for r in G:
        need(f"| {r['group']} | {r['percent, study page 4']}% | {r['who they are, study page 21']} | {r['what will solve poverty, study page 21']} |" in page, r['group'])
        need([r['kryptonite, climate guide']] == [k['kryptonite'] for k in K if k['page of the guide'] == r['page of the climate guide']], 'kryptonite of '+r['group'])
    for r in K:
        need(f"| {r['page of the guide']} | {r['audience']} | {r['superpower']} | {r['kryptonite']} |" in page, 'tips page '+r['page of the guide'])
    for r in M:
        need(f"${int(r['dollars committed']):,} | {r['purpose']} |" in page, r['grant'])
    need(f'${total:,}' in page, 'the sum')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {}
        for n in {r['file'] for r in Q}:
            if n.endswith('.pdf'):
                T[n] = [flat(p) for p in subprocess.run(['pdftotext', str(args.papers/n), '-'], capture_output=True, text=True, check=True).stdout.split('\f')]
            else:
                s = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', (args.papers/n).read_text(encoding='utf-8'))
                T[n] = [re.sub(r' ([.,;:])', r'\1', flat(html.unescape(re.sub('<[^>]+>', ' ', s))))]
        for r in Q:
            s = T[r['file']][int(r['page'])-1 if r['page'] else 0]
            need(r['exact words'] in s and r['exact words']+'zz' not in s, r['exact words'][:70])
        guide, study = T['harmony_climate.pdf'], T['harmony_audience_narratives.pdf']
        need(f'all {len(guide)-1} pages' in page, 'pages of the guide')
        need([i for i, p in enumerate(guide, 1) if 'kryptonite' in p.lower()] == [int(r['page of the guide']) for r in K], 'tips pages, counted again')
        need(all('superpower is '+r['superpower'] in guide[int(r['page of the guide'])-1] and 'kryptonite is '+r['kryptonite'] in guide[int(r['page of the guide'])-1].replace('."', '"') for r in K), 'the words of the tips pages')
        need('gates' not in ' '.join(guide).lower() and 'earth alliance' in ' '.join(guide).lower(), 'who is named in the guide')
        for r in G:
            need(r['percent, study page 4']+'%' in study[3], 'share of '+r['group'])
            cells = r['who they are, study page 21'].split()+r['what will solve poverty, study page 21'].split()
            need(all(w in study[20] for w in cells), 'summary of '+r['group'])
        with (args.papers/'gates_harmony_grants.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = {r['GRANT ID']: r for r in csv.DictReader(f)}
        need(set(rows) == {r['grant'] for r in M} and all(rows[r['grant']]['AMOUNT COMMITTED'] == r['dollars committed'] and rows[r['grant']]['PURPOSE'] == r['purpose'] for r in M), 'the grants, counted again')
        print(len(Q), 'quotations found,', len(guide)-1, 'pages of the guide searched again.')
    for link in re.findall(r'\]\((?!<?https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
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
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
