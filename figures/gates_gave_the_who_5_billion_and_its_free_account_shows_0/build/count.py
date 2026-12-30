"""Check the tables, the page, the card and all pixels. --papers FOLDER looks every sum up again in the documents."""
import argparse
import csv
import hashlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Gates gave the WHO $5 billion, and $0 to its free account.'
G, F, A, V, U, S = ['Gates Foundation, main fund, dollars', 'Gates Foundation, free account, dollars', 'all givers, free account, dollars', 'all givers, all voluntary money, dollars', 'United States, main fund, dollars', 'Gates Foundation, special programs (mostly polio), dollars']
SUM = 'dollars, 2008 to 2025'
B_SUM, O_SUM, O_FREE = 'Gates Foundation, side funds, dollars', '2025, main fund, dollars', '2025, free account, dollars'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def spaced(n):
    """a number as the WHO prints it"""
    return f'{abs(n):,}'.replace(',', ' ')


def words(p):
    return re.sub(r'\s+', ' ', subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout)


def check(args):
    Y, Z, R, B, O = [draw_card.table(n) for n in ('by_year', 'free_account_by_giver', 'free_account_ranked', 'side_funds', 'others_2025')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    years = ['2008-09', '2010-11']+[str(y) for y in range(2012, 2026)]
    need([r['years'] for r in Y] == years, 'a year is missing')
    total = {k: sum(int(r[k]) for r in Y) for k in (G, F, A, V, U)}
    need(total[F] == 0 and round(total[G]/1e9, 1) == 5.0, 'the title')
    for r in Y:
        need(abs(sum(int(z['dollars']) for z in Z if z['years'] == r['years'])-int(r[A])) <= 2, 'the givers do not add up to the account: '+r['years'])
        need(f"| ${int(r[G]):,} | $0 | ${int(r[A]):,} | ${int(r[V]):,} | {100*int(r[G])/int(r[V]):.1f}% |" in page, 'a year on the page: '+r['years'])
        need(f"{r['years']} {int(r[G])/(2 if '-' in r['years'] else 1)/1e6:.0f}" in alt, 'a year in the description: '+r['years'])
    need(not any(re.search('gates|united states', z['giver'], re.I) for z in Z+R), 'Gates or the United States among the givers of the account')
    added = {}
    for z in Z:
        added.setdefault(z['giver'], []).append((int(z['dollars']), z['years']))
    need(len(added) == len(R) and [int(r[SUM]) for r in R] == sorted((int(r[SUM]) for r in R), reverse=True), 'the ranking')
    for i, r in enumerate(R, 1):
        x = added[r['giver']]
        need(int(r['rank']) == i and int(r[SUM]) == sum(a for a, _ in x) and int(r['documents with a sum, of 16']) == len({b for _, b in x}), 'a giver: '+r['giver'])
        need(f"| {i} | {r['giver']} | ${int(r[SUM]):,} |" in page, 'a giver on the page: '+r['giver'])
    need([r['giver'] for r in R[:3]] == ['United Kingdom', 'Sweden', 'Australia'], 'the three largest')
    polio = [r for r in Y if r[S]]
    need(len(polio) == 10 and 2*sum(int(r[S]) for r in polio) > sum(int(r[G]) for r in polio), 'most since 2016')
    need(total[U] > total[G] and total[G] > 2*total[A], 'more from the United States, or more than twice')
    side = sum(int(r[B_SUM]) for r in B)
    need([r['years'] for r in B] == years[1:] and f'at least ${side:,} from 2010 to 2025' in page and f'at least ${side:,} more from Gates' in limits, 'the side funds')
    need(len(O) == 6 and all(int(r[O_FREE]) == 0 and f"| {r['giver']} | {r['page in the file']} | ${int(r[O_SUM]):,} | $0 |" in page and r['giver'] not in added for r in O), 'the other donors of 2025')
    need(len(alt) <= 1200, 'the description is too long')
    others = sum(int(r[SUM]) for r in R if r['kind'] != 'country')
    known = {int(r[k]) for r in Y for k in (G, A, V)} | set(total.values()) | {int(r[SUM]) for r in R} | {sum(int(r[S]) for r in polio), sum(int(r[G]) for r in polio), others, 50000000, 3000000, 5000000, 198263, 181277182, 181277182-160422285, 220631541, 41079270+166741709, 123762, side, total[G]+side} | {int(r[O_SUM]) for r in O}
    for name, text in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in re.findall(r'\$(\d{1,3}(?:,\d{3})+)', text):
            need(int(x.replace(',', '')) in known, name+' has a sum that is in no table: $'+x)
        need(not re.search(r'\b(bought|bribed|controls)\b', text, re.I), name+' says too much')
    need({'851', '252', '221'} == {f'{int(r[SUM])/1e6:.0f}' for r in R[:3]} and all(f'${x} million' in alt for x in ('851', '252', '221')), 'the three largest in the description')
    need(f'{100*total[A]/total[V]:.1f}% of all voluntary money' in page and f'| {100*total[G]/total[V]:.1f}% |' in page, 'the shares')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for x in ('What this page does not show', '## Check it', 'not of the WHO\'s whole budget', 'The United States shows $0 there, too', 'Almost nobody outside governments', 'named no donors for it', 'to provide general operating support'):
        need(x in page, 'a limit is missing: '+x)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        src = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    need(len(src) == 18, 'a source is missing')
    if args.papers:
        for r in src:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
        with ThreadPoolExecutor(4) as pool:
            texts = list(pool.map(lambda d: words(args.papers/d['file']), src[:16]))
        for r, t in zip(Y, texts):
            need(re.search('core voluntary contributions account[^0-9]*(?:1 )?'+spaced(int(r[A])), t, re.I), 'the account: '+r['years'])
            need(re.search(r'Total voluntary contributions(?: \(note 2\))?(?: \d)? '+spaced(int(r[V])), t), 'all voluntary money: '+r['years'])
            row = re.search(r'(?:Gates Foundation|MELINDA GATES FOUNDATION|Melinda Gates Foundation|Gates Foundation \(previously(?: Bill &)?)(?: \(\w+\))? ((?:\d{1,3}(?: \d{3})* )+?)'+spaced(int(r[G]))+r'(?!\d| \d{3} )', t, re.I)
            need(row, 'the Gates row: '+r['years'])
            for z in Z:
                if z['years'] == r['years'] and 'will by' not in z['giver'] and 'miscellaneous' not in z['giver']:
                    need(spaced(int(z['dollars'])) in t, 'a giver: '+z['years']+' '+z['giver'])
        for r, t in zip(B, texts[1:]):
            need(re.search(r'Gates Foundation(?: \(previously Bill & Melinda Gates Foundation\))? [()\d ]+ '+spaced(int(r[B_SUM]))+r'(?!\d)', t, re.I) or r['years'] == '2013' and spaced(int(r[B_SUM])) in t, 'the side funds: '+r['years'])
        last = texts[15]
        for r in O:
            need(re.search(re.escape(r['giver'])+r' [()\d ]+ '+spaced(int(r[O_SUM]))+r'(?!\d)', last), 'a donor of 2025: '+r['giver'])
        for x in ('includes funds received to support the Programme budget as a whole, considered fully or highly flexible; and funds that are earmarked only at the level of the category.', 'mainly represents revenue for activities related to poliomyelitis', 'Hamdard Foundation Pakistan 50 000 50 000', 'United States of America (Note 2) 220 631 541 220 631 541', '41 079 270 166 617 947 123 762 166 741 709'):
            need(x in last, 'not in the list for 2025: '+x)
        need('181 277 182' in texts[1], 'the later sum for 2008-09')
        with (args.papers/src[17]['file']).open(encoding='utf-8') as f:
            grants = {r['GRANT ID']: r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
        a, b = grants['OPP1053393'], grants['INV-010731']
        need((a['PURPOSE'], a['AMOUNT COMMITTED'], a['DATE COMMITTED']) == ('to provide general operating support', '50000000', '2012-11') and 'Global Fund and UNITAID Initiatives' in a['TOPIC'], 'the gift of 2012')
        need(b['PURPOSE'] in page and b['AMOUNT COMMITTED'] == '3000000', 'the gift of 2017')
        need(a['TOPIC'].split('|')[0] == 'Global Fund and UNITAID Initiatives', 'the first topic of 2012')
        need(sorted((k, r['AMOUNT COMMITTED'], r['DATE COMMITTED']) for k, r in grants.items() if 'general operating' in r['PURPOSE'].lower() or 'general support' in r['PURPOSE'].lower()) == [('OPP1053393', '50000000', '2012-11'), ('OPP27846', '5000000', '2003-06'), ('OPP35418', '198263', '2004-09')], 'the gifts for general support')
        need([r['DATE COMMITTED'] for r in grants.values() if 'unitaid' in r['PURPOSE'].lower() and r['AMOUNT COMMITTED'] == '50000000'] in (['2017-10', '2007-11'], ['2007-11', '2017-10']), 'the two gifts to Unitaid')
        print('Every sum found again in the 16 documents; the grants in the file of the foundation.')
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
        sys.exit('count: FAIL: '+str(exc))
