"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts the grants again."""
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
PAID, USD = 'million dollars, November 2009 to June 2016', 'dollars committed'
GRANTS = 'gates_committed_grants_updated_20261215.csv'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t, lines=False):
    t = html.unescape(t)
    if lines:  # the numbers in the margin and the page breaks of a Florida bill
        t = re.sub(r'(?m)^\s*\d{1,4}(?=\s)', '', t)
        t = re.sub(r'(?m)^.*(?:Page \d+ of \d+|CODING:|ENROLLED|Legislature +CS|2011736).*$', '', t)
    return re.sub(r'[^a-z0-9$]', '', t.lower())


def check(args):
    F, G, W, V, S = [draw_card.table(n) for n in ('every_gates_grant_in_florida', 'every_gates_grant_to_the_district', 'who_paid_in_tampa', 'the_law_in_two_versions', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    usd = lambda n: f'${int(n):,}'
    need((len(F), len(G), len(W), len(V), len(S)) == (434, 8, 5, 6, 37), 'a row is missing')
    need([r['rank'] for r in F] == [str(i+1) for i in range(434)], 'the ranks')
    big = [r for r in F if int(r[USD]) >= 75000000]
    need(len(big) == 1 and (big[0]['receiver'], big[0][USD], big[0]['grant number']) == ('Hillsborough County Public Schools', '80870000', 'OPP1006121'), 'the one above the bar')
    need(sum(int(r[USD]) for r in G) == 85447153, 'the grants to the district')
    need([(r['who'], r[PAID], r['percent, as printed']) for r in W] == [("Gates's foundation", '81', '31'), ('The school district', '134.6', '51'), ('Federal programs', '44.2', '17'), ('Local gifts and other funds', '2.5', '1'), ('All', '262.2', '100')], 'who paid')
    need(all(abs(100*float(r[PAID])/262.2-int(r['percent, as printed'])) < .9 for r in W[:3]), 'the shares')
    need(page.startswith("# Florida's law made room for Bill Gates's teacher plan. The plan failed.\n") and len(alt) < 2000, 'headline or ALT')
    head, body = page.split('](CARD.png)', 1)
    need(all(f"| {r['receiver']} | {r['month committed']} | {usd(r[USD])} | {r['purpose']} |" in body for r in F[:7]), 'a grant on the page')
    need(all(f"| {r['who']} | ${r[PAID]} million | {r['percent, as printed']}% |" in body for r in W if r[PAID] != 'not printed'), 'who paid, on the page')
    need(all(r['its words'] in body for r in S if r['key'] not in ('announced', 'award', 'inequity', 'ended')) and all(r['its words'] in body for r in V), 'a passage is wrong below the picture')
    need(f'[{usd(85447153)}]' in body and f'**{usd(80870000)}**' in body and usd(80870000) in limits and '$178.8 million, 68%' in body, 'a sum below the picture')
    need(all(x in limits for x in ('August 1, 2017', 'better progress than other districts', 'eligible for')), 'a limit')
    need(all(f'${r[PAID]} million' in x for r in W[:3] for x in (alt, head)) and all(f"{r['receiver']} {r['month committed'][:4]} ${int(r[USD])/1e6:.1f} million" in alt for r in F[:3]) and 'better progress than other districts' in head and alt.count('better progress than other districts') == 1 and 'eligible for' in alt, 'a sum in the description')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace')
        for r in S:
            need(flat(r['its words']) in flat(re.sub(r'(?<=grant\.)81|Summary +xv', '', text(r['saved file']))), r['saved file']+': '+r['its words'][:60])
        for r in V:
            t = text(r['saved file'])
            need(flat(r['its words']) in flat(t, True), 'the law: '+r['version'])
            need(not re.search(r'gates|hillsborough', t, re.I), 'a name in the law: '+r['version'])
        need('75 million' in text('sb736_filed.txt') and '75 million' in text('sb736_c1.txt') and '75 million' not in text('sb736_enrolled.txt'), 'the bar, in the draft only')
        # first way: the columns; second way: the raw lines of the file
        lines = text(GRANTS).splitlines()
        rows = [r for r in csv.DictReader(lines[1:]) if r['GRANTEE STATE'] == 'Florida']
        need(sorted((r['GRANT ID'], r['AMOUNT COMMITTED']) for r in rows) == sorted((r['grant number'], r[USD]) for r in F), 'the Florida grants, counted again')
        raw = [x for x in lines if re.search(r',\d{4}-\d\d,\d*,\d+,(?:"[^"]*"|[^,]*),(?:"[^"]*"|[^,]*),"?Florida"?,', x)]
        need(len(raw) == 434 and sum(int(re.search(r',(\d+),(?:"[^"]*"|[^,]*),(?:"[^"]*"|[^,]*),"?Florida"?,', x)[1]) >= 75000000 for x in raw) == 1, 'the raw lines')
        site = [r for r in csv.DictReader(lines[1:]) if 'sdhc.k12.fl.us' in r['GRANTEE WEBSITE']]
        need(len(site) == 8 and sum(int(r['AMOUNT COMMITTED']) for r in site) == 85447153, 'the district by its web address')
        need('$80,870,000' in text('grant.txt'), "the foundation's own page of the grant")
        i = text('air_impl2016.txt')
        need(all(x in i for x in ('($58.3 million)', '($53.9 million)', '($30.5 million)')) and 'ranged from 1 percent in HCPS' in re.sub(r'\s+', ' ', i), 'figure 1.2')
        i = text('rand2018.txt')
        need(all(x in i for x in ('$262.2 M', '($81 M)', '($134.6 M)', '($44.2 M)', '($2.5 M)')) and 'November 2009 and June 2016' in i, 'figure 9.1')
        print(len(S+V), 'quotations found in their papers, 434 grants counted again in two ways.')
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
