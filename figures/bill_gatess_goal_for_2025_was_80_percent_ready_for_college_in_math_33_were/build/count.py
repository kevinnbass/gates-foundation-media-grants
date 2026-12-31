"""count.py --check [--papers FOLDER]: counts the marks of the 19 programs again, holds README.md, LIMITS.md and ALT.txt against the tables, draws the card again and checks MANIFEST.sha256.
--papers also finds every quotation in its saved paper (a PDF needs its text beside it, made by pdftotext -layout). The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re, sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
SIDE = {'worked': 'against', 'worked in part': 'against', "didn't work": 'for', 'no study with a comparison group': 'unclear', 'too early': 'unclear'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(n):
    with (ROOT/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = re.sub('[\u2018\u2019]', "'", re.sub('[\u201c\u201d]', '"', s))
    return re.sub(r'[\s\u2013\u2014-]+', '', s).lower()


def check(papers):
    G, P, Q, S = rows('tables/goal_and_test.tsv'), rows('tables/the_19_programs.tsv'), rows('tables/quotations.tsv'), {r['id']: r for r in rows('sources.tsv')}
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    need([int(r['percent']) for r in G] == [80, 33, 35, 37, 37, 40, 38], 'the goal and the test')
    for r in G:
        need(f"| {r['percent']} | {r['class_or_year']} |" in page, 'not on the page: '+r['what'])
    need(all(f'{r["percent"]}%' in alt for r in G[:3]) and 'goal of 80 percent and results of 33 and 35 percent' in limits, 'ALT.txt or LIMITS.md')
    need(len(P) == 19 and [int(r['no']) for r in P] == list(range(1, 20)), '19 programs')
    for r in P:
        for who in ('first', 'blind'):
            need(SIDE[r[f'mark_{who}_reader']] == r[f'side_{who}_reader'], 'mark and side: '+r['program'])
        need(int(r['committed_million_dollars']) >= 100, 'under $100 million: '+r['program'])
        need(f"| {r['program']} | {r['years']} | {int(r['committed_million_dollars']):,} |" in page, 'not on the page: '+r['program'])
    a, b = (Counter(r[f'side_{who}_reader'] for r in P) for who in ('first', 'blind'))
    for name, c in (('First', a), ('Second, blind', b)):
        need(f"| {name} | {c['against']} | {c['for']} | {c['unclear']} |" in page, 'the count on the page: '+name)
    both = Counter(r['side_first_reader'] for r in P if r['side_first_reader'] == r['side_blind_reader'])
    need(both == {'against': 10, 'for': 2, 'unclear': 6} and 'Both put 10 on the side of the programs and 2 against them' in page, f'where both agree: {dict(both)}')
    need([r['program'] for r in P if r['side_first_reader'] != r['side_blind_reader']] == ['Charter schools'], 'the split')
    need(all(r['source'] in S for r in P+Q+G if r.get('source')) and all(r['paper'] in S for r in G), 'a source without its row')
    if papers:
        T = {}
        for i, r in S.items():
            f = papers/r['file']
            need(digest(f) == r['sha256'], 'another file: '+r['file'])
            t = (f.with_suffix('.txt') if f.suffix == '.pdf' else f).read_text(encoding='utf-8', errors='replace')
            T[i] = plain(html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', t, flags=re.S))) if f.suffix == '.html' else t)
        n = 0
        for r in Q+[r for r in P if r['source']]:
            need(plain(r['exact_words']) in T[r['source']], 'not in its paper: '+r['source']+' '+r['exact_words'][:60])
            n += 1
        need(plain('the kids got nothing for it') not in T['S1'], 'the control')
        print(f'{n} quotations stand in their papers.')
    for link in re.findall(r'\]\((?!https?:|\.\./)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    import draw_card_v2
    v2 = draw_card_v2.draw()
    for n, w in (('CARD__v2.png', None), ('preview1000__v2.png', 1000), ('preview390__v2.png', 390)):
        want = v2 if w is None else v2.resize((w, round(v2.height*w/v2.width)), Image.Resampling.LANCZOS)
        with Image.open(ROOT/n) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+n)
    need(all(f'{x}%' in (ROOT/'ALT__v2.txt').read_text(encoding='utf-8') for x in (40, 80, 33, 38, 35)), 'ALT__v2.txt')
    im = draw_card.draw()
    for n, w in (('CARD.png', None), ('preview1000.png', 1000), ('preview390.png', 390)):
        want = im if w is None else im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
        with Image.open(ROOT/n) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+n)
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        need(digest(ROOT/n) == h, 'manifest: '+n)
    print(f'Goal 80. Class of 2024: math 33, reading 35. Programs, first reader {dict(a)}, blind reader {dict(b)}, both {dict(both)}')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args().papers)
    except (ValueError, KeyError, OSError, IndexError) as e:
        sys.exit('count: FAIL: '+str(e))
