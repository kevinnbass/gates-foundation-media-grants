"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its paper and reads grants and payments again."""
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
TITLE = "Bill Gates's foundation committed $71 million to a birth control microchip"
COM, FOR, WHY, PAID, SUM = 'committed, dollars', 'for the birth control chip', 'purpose, in the words of the foundation', 'paid, dollars', 'paid since 2015, dollars'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    G, P, D, Q, S = [draw_card.table(n) for n in ('the_grants', 'paid_by_year', 'the_dates', 'the_passages', 'the_steps')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    usd = lambda n: f'${int(n):,}'
    q = {r['key']: r for r in Q}
    need((len(G), len(P), len(D), len(Q), len(q)) == (6, 12, 4, 31, 31), 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) < 900, 'headline or ALT')
    chip = [r for r in G if r[FOR] == 'yes']
    total = sum(int(r[COM]) for r in chip)
    need(len(chip) == 3 and total == 70951403 and usd(total) in page, 'the three grants')
    need(all(f"| {r['date']} | {r['company']} | {usd(r[COM])} | \"{r[WHY]}\" (" in page and r['address'] in page for r in chip), 'a grant on the page')
    s, size = 0, 'size of that grant in the tax return, dollars'
    mil = lambda n: f'${int(n)/1e6:.1f} million'
    for r in S:
        s += int(r['added, dollars'])
        need(s == int(r['committed so far, dollars']), 'the running sum of the step of '+r['when'])
        need(mil(s) in page and mil(s) in alt, 'the step of '+r['when'])
    need([r['when'] for r in S] == ['December 2012', 'January 2014', '2017', '2019', 'June 2021'] and s == total, 'the five steps')
    need([int(S[i]['added, dollars']) for i in (0, 4)] == [int(chip[i][COM]) for i in (0, 2)], 'the first and the last step')
    need(sum(int(r['added, dollars']) for r in S[1:4]) == int(chip[1][COM]) and int(S[2]['added, dollars']) == int(S[2][size])-int(S[1][size]), 'the raises')
    need(all(usd(r[size]) in page for r in S[1:4]) and usd(int(S[3][size])-int(chip[1][COM])) in page, 'the sizes in the tax returns')
    s = 0
    for r in P:
        s += int(r[PAID])
        need(s == int(r[SUM]), 'the running sum of '+r['year'])
        need(f"| {r['year']} | {r['company']} | {usd(r[PAID])} | {usd(s)} |" in page, 'a payment on the page')
    first = sum(int(r[PAID]) for r in P if r['company'] == 'Microchips Biotech')
    need((s, first, s-first) == (59205301, 15855390, 43349911) and all(usd(x) in page for x in (s, first, s-first)), 'what was paid')
    two = sum(int(r[COM]) for r in chip[:2])
    need(usd(two) in page and usd(two-first) in page and two-first == 6150085, 'the first two grants')
    need(all(r['passage'] in q for r in D), 'a date without its passage')
    said = [flat(r['the words']) for r in Q]+[flat(r[WHY]) for r in G]
    joined = flat(' '.join(q[k]['the words'] for k in ('visit', 'asked')))
    own = {'Non-dilutive capital'}
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(quoted in own or any(flat(quoted) in w for w in said+[joined]), name+' quotes what is in no table: '+quoted[:60])
    for words, where in (('user and clinician interface', page), ('user and clinician interface', limits), ('isn\'t cleared for human tests', alt), ('not all paid', alt), ('not Gates', alt), ('seven women', alt), ('seven women', limits), ('seven women', page), ('The woman holds the remote', page), ('the woman holds the remote', alt), ('$5.6 million', limits), ('Not cleared isn\'t refused', page), ('only being explored', page), ('affordable supply in poor countries', limits)):
        need(words in where, 'missing: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8')
        for r in Q:
            need(flat(r['the words']) in flat(text(r['saved file'])), r['saved file']+': '+r['the words'][:60])
        need(flat('It has been approved for clinical investigation in humans') not in flat(text('biospace_20261030.txt')), 'the control was found')
        for r in G:
            t = text(r['saved file'])
            need(re.search(r'(?m)^Committed amount\n\$([\d,]+)$', t)[1].replace(',', '') == r[COM] and re.search(r'(?m)^Purpose\n(.+)$', t)[1].strip() == r[WHY] and re.search(r'(?m)^Date\n(.+)$', t)[1].strip() == r['date'], 'the grant page of '+r['date'])
        year, sizes = None, {}
        for line in text('gates_990pf_2015_2021_microchips_dare_entries.txt').split('\n'):
            m = re.match(r'(\d{18})\.xml (\d{4})-12-31', line)
            year = m.groups() if m else year
            m = re.search(r"'GrantDt', '2014-01-09'\), \('GrantAmt', '(\d+)'", line)
            if m:
                sizes[int(year[1])] = (m[1], year[0])
        need([sizes[y][0] for y in range(2015, 2022)] == [S[1][size]]*2+[S[2][size]]*2+[S[3][size]]*3, 'the grant of January 2014 in the tax returns')
        need(all(sizes[y][1] in S[i]['where it is'] for y, i in ((2015, 1), (2017, 2), (2019, 3))), 'the file of a tax return')
        listed = [l.split('\t') for l in text('gates_list_rows_microchips_dare.tsv').strip().split('\n')]
        need(sorted(int(c[6]) for c in listed) == sorted(int(r[COM]) for r in G), 'the list of the foundation')
        rows = {tuple(l.split('\t')[i] for i in (0, 5)) for l in text('lake_990pf_rows.tsv').strip().split('\n') if '\tPF-paid\t' in l}
        need('\t2015\t1504\tMICROCHIPS BIOTECH INC\tLEXINGTON\tMA\t02421\t5708505\t' in text('gates_paid_2015_2024_rows.tsv'), 'the payment of 2015')
        rows.add(('2015', '5708505'))
        need(all((r['year'], r[PAID]) in rows for r in P[:-1]), 'a payment of the tax returns')
        need(len(rows) == 11+4, 'the four payments for other products')
        print(len(Q), 'passages found in their papers, six grants, five steps and twelve payments read again.')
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
