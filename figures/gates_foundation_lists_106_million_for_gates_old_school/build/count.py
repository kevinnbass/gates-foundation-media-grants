"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the grants again in two ways and looks up every passage."""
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
TITLE = "The Gates Foundation lists $106.2 million for Gates's old school"
LIST = 'gates_committed_grants_updated_20261215.csv'
WHAT = {'general support': (8, 225000), 'scholarship fund': (1, 50000), 'operating support': (5, 5300000), 'capital campaign': (3, 75667022), 'STEM building': (1, 25000000)}
PURPOSE = 'COMMUNITY ENGAGEMENT GRANTMAKING'
BOTH = (4535, 6944301745)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def total(rows):
    return len(rows), sum(int(r['dollars']) for r in rows)


def check(args):
    G, S, T, U, E = [draw_card.table(n) for n in ('lakeside_commitments', 'what_they_wrote', 'tax_returns', 'students', 'education_topics')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(total(G) == (18, 106242022), 'the sum of the commitments')
    need(G[0]['month'] == '1995-06', 'the first month')
    need((int(E[-1]['commitments']), int(E[-1]['dollars'])) == BOTH and len(E) == 3, 'the education topics')
    need({k: total([r for r in G if r['what for'] == k]) for k in {r['what for'] for r in G}} == WHAT, 'what the money is for')
    need(sum(sorted(int(r['dollars']) for r in G)[-3:]) == 95000000, 'the three largest')
    need(sum(int(r['dollars']) for r in T if r['paid or approved'] == 'paid') == 25150000 and len(T) == 7, 'the tax returns')
    need(all(r['purpose on the return'] == PURPOSE for r in T), 'the purpose on the returns')
    need([r['grade'] for r in U] == [str(n) for n in range(5, 13)]+['all'] and sum(int(r['students 2026-27']) for r in U[:-1]) == int(U[-1]['students 2026-27']) == 899, 'the students')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) <= 1000, 'headline or ALT')
    york = {r['key']: r['the words'] for r in S}['new_york']
    for w in ('71.6 percent', '62.2 percent'):
        need(w in york and w in page, 'the study of New York: '+w)
    for r in G:
        need(f"| {r['month']} | ${int(r['dollars']):,} | {r['words of the list']} |" in page, 'a commitment on the page: '+r['grant id'])
    dollars = {f"${int(r['dollars']):,}" for r in G+T} | {f'${n:,}' for n in (106242022, 95000000, 25150000, BOTH[1])}
    words = {'$106.2 million', '$5.7 million', '$40 million', '$30 million', '$25 million', '$4 million', '$2 billion', '$25.15 million'}
    said = [flat(r['the words']) for r in S]+[flat(r['words of the list']) for r in G]+['education', 'k12education']
    for name, text in (('the page', page), ('the limits', limits), ('the description', alt)):
        for n in re.findall(r'\$[\d,.]*\d(?: (?:million|billion))?', text):
            need(n in dollars or n in words, name+' has a sum that is in no table: '+n)
        for quoted in re.findall(r'"([^"]+)"', text):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
        for bad in ('hid ', 'diverted from', 'per pupil', 'instead of public schools', 'got away'):
            need(bad not in text, name+' says: '+bad)
    for block in re.findall(r'(?m)^> (.+)$', page):
        need(any(flat(block) in w for w in said), 'a passage is wrong on the page: '+block[:60])
    for w in ('money was taken from public schools', 'about 30% of the students', 'not payments', 'earlier Gates family foundations'):
        need(w in limits, 'missing in the limits: '+w)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        with (args.papers/LIST).open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))[2:]
        by_name = {r[0]: r for r in rows if r[1] == 'Lakeside School' and r[8] == 'Seattle'}
        by_site = {r[0]: r for r in rows if 'lakesideschool.org' in r[7]}
        need(by_name == by_site and len(rows) == 42864 and 'OPP473' in by_site, 'the two counts of the list')
        need({k: (r[4], r[6], r[2], r[3], r[12]) for k, r in by_name.items()} == {r['grant id']: (r['month'], r['dollars'], r['words of the list'], r['division'], r['topic']) for r in G}, 'the table and the list')
        for r in E:
            asked = {'Education', 'K-12 Education'} if r is E[-1] else {r['topic on the list']}
            hits = [x for x in rows if asked & set(x[12].split('|'))]
            need((str(len(hits)), str(sum(int(x[6]) for x in hits)), min(x[4] for x in hits)) == (r['commitments'], r['dollars'], r['first month']), 'the education topics: '+r['topic on the list'])
        text = {}
        for r in S:
            n = r['saved file']
            text.setdefault(n, flat((args.papers/n).read_text(encoding='utf-8', errors='replace')))
            if n == 'headed.txt':  # two columns in the saved words
                parts = {'new_york': ('to 71.6 percent for target SSC enrollees', 'from 62.2 percent for their control group'),
                         'new_york_funders': ('The consortium of funders was led by the Bill &', 'Melinda Gates Foundation, the Carnegie Corporation', 'of New York, and the Open Society Institute.'),
                         'new_york_paid': ('This report and the study upon which it is based are', 'funded by the Bill & Melinda Gates Foundation.')}[r['key']]
                need(all(flat(w) in text[n] and flat(w) in flat(r['the words']) for w in parts), 'the study of New York')
            else:
                need(flat(r['the words']) in text[n], n+': '+r['the words'][:60])
        need(flat('we fell short in every case') not in text['letter2009.txt'], 'control of the words')
        print(len(by_name), 'commitments counted by name and by website,', len(S), 'passages found.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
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
