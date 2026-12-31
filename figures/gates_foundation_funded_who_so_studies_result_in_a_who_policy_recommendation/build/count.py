"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document and counts the grants again, two ways."""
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
TITLE = 'Gates\'s foundation funded WHO so studies "result in a WHO policy recommendation"'
PURPOSE = "purpose in the foundation's words"
LIST = 'gates_committed_grants_updated_20261215.csv'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def end(month, months):
    y, m = map(int, month.split('-'))
    m = m-1+int(months)
    return f'{y+m//12}-{m%12+1:02d}'


def count_again(folder, grants):
    """the grants from the whole list: once by the name of the treatment, once by plain words with everything else ruled out"""
    with (folder/LIST).open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.reader(f) if len(r) == 13 and '2003-09' <= r[4] <= '2010-03']
    need(len(rows) > 3000, 'the list is too short')
    one = {r[0]: r for r in rows if re.search(r'IPTi\b|intermittent (preventi?ve|presumptive)|preventive intermittent|intermittent sulfadoxine', r[2]+' '+r[2].lower())
           and re.search(r'infan|immuni[sz]ation|IPTi\b', r[2], re.I)}
    two = {}
    for r in rows:
        words = set(re.findall(r'[a-z]+', r[2].lower()))
        if 'ipti' in words or (words & {'infants', 'infant', 'immunization', 'immunisation'} and 'intermittent' in words):
            two[r[0]] = r
    have = {r['grant']: r for r in grants}
    need(set(one) == set(two) == set(have), 'the two counts of the grants differ')
    for k, r in one.items():
        h = have[k]
        need([r[1], r[2], r[4], r[5], r[6]] == [h['receiver'], h[PURPOSE], h['month'], h['months'], h['dollars committed']], 'grant '+k)
    need('OPP41783' not in one and any(r[0] == 'OPP41783' for r in rows), 'control: a grant for older children')
    print(len(one), 'grants found again, two ways, among', len(rows))


def check(args):
    S, G, A = (draw_card.table(n) for n in ('the_record', 'the_13_grants', 'who_was_there_in_april_2009'))
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(G), len(A)) == (40, 13, 6), 'a row is missing')
    who = sum(int(r['dollars committed']) for r in G if r['side'] == 'WHO')
    rest = sum(int(r['dollars committed']) for r in G if r['side'] != 'WHO')
    need((who, rest) == (3611906, 30309817), 'the sums')
    need(all(end(r['month'], r['months']) == r['listed end'] for r in G), 'a listed end')
    for number in (who, rest, who+rest):
        need(f'${number:,}' in page, 'a sum on the page')
    for r in G:
        need(f"| {r['month']} | {r['receiver']} | {r[PURPOSE]} | ${int(r['dollars committed']):,} | {r['listed end']} |" in page, 'a grant on the page: '+r['grant'])
    need([int(r['people']) for r in A] == [9, 4, 5, 2, 1, 1], 'the people of April 2009')
    need(all(f"| {r['who']} | {r['people']} |" in page for r in A), 'the people on the page')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) <= 1000, 'headline or ALT')
    for words in ('eleven grants', '$30.3 million', '$3.6 million', '$2.2 million', 'severe skin reactions', 'October 2006 to July 2012', 'about 30%', 'Larger field studies had not reported such reactions'):
        need(words in alt, 'missing in the description: '+words)
    said = [flat(r['the words']) for r in S]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        words = words.replace(TITLE, '').replace('"IPTi" is short', '')
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
        for quoted in re.findall(r'^> (.+)$', words, re.M):
            need(any(flat(quoted) == w for w in said), name+' has a changed passage: '+quoted[:60])
        for bad in ('bought', 'bribe', 'fired', 'was paid to WHO', 'paid for research', 'paid for the research'):
            need(bad not in words, name+' says: '+bad)
    for words in ('in 2007 they said no', 'about 30%', 'When or why Arata Kochi left', 'only lists who was there', 'Who paid for all six trials'):
        need(words in limits, 'missing in the limits: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat((args.papers/n).read_text(encoding='utf-8-sig', errors='replace')) for n in {r['saved file'] for r in S}}
        for r in S:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        need(flat('can be recommended as a strategy for general deployment') not in text['who_teg_apr2009.txt'], 'control')
        print(len(S), 'quotations found in their documents.')
        count_again(args.papers, G)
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
