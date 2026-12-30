"""Check tables, page, card and all pixels. --papers FOLDER counts the grants again and finds every passage in its saved page."""
import argparse
import csv
import hashlib
import html
import re
import sqlite3
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Gates funded both groups behind a study. Education Week's story omits it."
NAMES = ('TNTP', 'Zearn', 'Education Week')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def covers(month, term):
    """does a term that is counted from its month reach May 2021?"""
    y, m = map(int, month.split('-'))
    return 0 <= (2021-y)*12+5-m < int(term)


def papers(folder, G, Q):
    """the second way: the list goes into a database, which does the arithmetic with calendar days"""
    db = sqlite3.connect(':memory:')
    db.execute('create table g(id text primary key, who text, why text, month text, term int, usd int)')
    with (folder/'grants.csv').open(encoding='utf-8-sig', newline='') as f:
        need(next(f).strip() == '"Updated 15 December, 2026"', 'the day of the list')
        for r in csv.DictReader(f):
            db.execute('insert into g values(?,?,?,?,?,?)', (r['GRANT ID'], r['GRANTEE'], ' '.join(r['PURPOSE'].split()), r['DATE COMMITTED'], int(r['DURATION (MONTHS)']), int(r['AMOUNT COMMITTED'])))
    need(db.execute('select count(*) from g').fetchone()[0] == 42864, 'the length of the list')
    got = {r[0]: r[1:] for r in db.execute("select id, who, month, term, usd, iif(month<'2021-05','yes','no'), iif(month<='2021-05' and date(month||'-01', term||' months')>'2021-05-01','yes','no'), why from g where who in ('TNTP','Zearn','Education Week')")}
    mine = {r['grant']: (r['to'], r['month committed'], int(r['term in months']), int(r['dollars']), r['before May 2021'], r['term covers May 2021'], r['purpose on the list']) for r in G}
    need(got == mine, 'the grants, counted the second way')
    text = {n: flat((folder/n).read_text(encoding='utf-8')) for n in {r['saved file'] for r in Q}}
    page = {n: (folder/n).read_text(encoding='utf-8') for n in ('study.html', 'why.html')}
    for r in Q:
        need(flat(r['the words']) in text[r['saved file']], 'a passage: '+r['key'])
    need('gates' not in page['study.html'].lower() and 'zearn' in page['study.html'].lower(), 'Gates on the first page')
    a, b = page['why.html'].find('whats-the-best-way-to-address-unfinished-learning'), page['why.html'].find('(Both Zearn and the nonprofit')
    need(0 < a < b, 'the link before the note')
    for n, day in (('study.html', '2021-05-24'), ('why.html', '2022-10-19')):
        need('article:published_time" content="'+day in page[n], 'the day of '+n)
    print(len(mine), 'grants counted a second way,', len(Q), 'passages found.')


def check(args):
    G, S, Q = [draw_card.table(n) for n in ('commitments', 'totals', 'the_words')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(G), len({r['grant'] for r in G}), len(S), len(Q)) == (54, 54, 4, 11), 'a row is missing')
    for r in G:
        need(r['before May 2021'] == ('yes' if r['month committed'] < '2021-05' else 'no'), 'before or after: '+r['grant'])
        need(r['term covers May 2021'] == ('yes' if covers(r['month committed'], r['term in months']) else 'no'), 'the term: '+r['grant'])
        if r['before May 2021'] == 'yes':
            need(f"| {r['to']} | {r['month committed']} | {r['term in months']} | ${int(r['dollars']):,} | {r['term covers May 2021']} | {r['purpose on the list']} |" in page, 'a grant on the page: '+r['grant'])
    keys = list(S[0])[1:]
    for r, who in zip(S, (*[(n,) for n in NAMES], NAMES)):
        a = [x for x in G if x['to'] in who]
        b = [x for x in a if x['before May 2021'] == 'yes']
        c = [x for x in b if x['term covers May 2021'] == 'yes']
        e, late = [x for x in b if x not in c], [x for x in a if x not in b]
        want = [v for z in (b, c, e, late, a) for v in (len(z), sum(int(x['dollars']) for x in z))]
        need([int(r[k]) for k in keys] == want, 'the sums: '+r['to'])
        need('| '+' | '.join(f'${v:,}' if i % 2 else str(v) for i, v in enumerate(want[:6]))+' |' in page, 'the sums on the page: '+r['to'])
        if len(who) == 1:
            need(f'${want[1]/1e6:.1f} million in {want[0]} grants' in alt, 'the sums in the description: '+r['to'])
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE) and len(alt) <= 1100, 'headline or ALT')
    for grant in ('INV-016565', 'INV-035841', 'INV-106935', 'INV-104396', 'INV-092041'):
        r = next(x for x in G if x['grant'] == grant)
        need(f"${int(r['dollars']):,}" in page.split('## What the study compared')[0].split('| Education Week | 2019-04')[1], 'a grant in the words of the page: '+grant)
    need('$250,783' in alt, 'the grant to Zearn in the description')
    need(all(r['the words'] in page for r in Q), 'a passage is wrong on the page')
    said = [flat(r['the words']) for r in Q]+[flat(r['purpose on the list']) for r in G]+['usprogram', 'accordingtoarecentreport']
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for words in ('broke its policy', 'paid for the study', 'paid for the story', 'names all three ties', 'All children in the study used Zearn', '13 of the 29 grants', '$11,079,518'):
        need(words in limits, 'missing in the limits: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        papers(args.papers, G, Q)
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Tables, page, card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
