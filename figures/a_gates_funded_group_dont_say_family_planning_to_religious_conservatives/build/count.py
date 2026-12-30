"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation and every number in its document."""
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


def words(p):
    if p.suffix == '.pdf':
        s = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout
        s = re.sub(r'http://www\.hopethroughhealinghands\.org/\s+\d+', ' ', s)
    else:
        s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))
        s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def check(args):
    Q, C, G, X = [draw_card.table(n) for n in ('quotations', 'what_was_counted', 'grants', 'explained')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Gates-funded group: don\'t say "family planning" to religious conservatives\n') and len(alt) < 1000, 'headline or ALT')
    need(all(r['exact words'] in page and r['address'] in page for r in Q), 'the quotations on the page')
    total = sum(int(r['committed'].strip('$').replace(',', '')) for r in G)
    need(f'${total:,}' in page and f'${total:,}' in alt and total == 2060214, 'the two grants together')
    need([r['white negative %'] for r in C] == ['43', '39', '21', '15'], 'the four phrases')
    need(all(f"{r['phrase']} {r['white negative %']}%" in alt for r in C), 'the four phrases in ALT')
    need([r['all %'] for r in X] == ['63', '18', '13', '6'], 'the explained term')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t'))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: words(args.papers/r['file']) for r in S if not r['address'].startswith('tables/')}
        for r in Q:
            s = r['exact words'].replace('\u2019', "'")
            need(s in T[r['file']] and s+'zz' not in T[r['file']], 'not found: '+s[:70])
        for r in G:
            need(any(r['committed'] in s and r['month'] in s for k, s in T.items() if k.startswith('gates')), r['month'])
        for k in ('hthh_brief.pdf', 'longwoods.html'):
            for s in ('28.6% responded positively, 22% were neutral, yet 40% were negative', 'only 18% were positive, and 33% were negative',
                      '21% responded negatively as compared with 43% who responded negatively to family planning and 39% who responded negatively to international family planning',
                      '816 white respondents surveyed, 40% responded very positively or somewhat positively', '203 (25%) were neutral',
                      '51% had a very positive reaction or a somewhat positive reaction, while 31% were neutral. Only 15% were negative'):
                need(s in T[k], k+': '+s)
        print(len(Q), 'quotations and all shares of the four phrases found. The 63% stands in a picture on PDF page 10 and has to be looked at.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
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
        sys.exit('count: FAIL: '+str(exc))
