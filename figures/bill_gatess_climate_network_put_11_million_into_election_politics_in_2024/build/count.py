"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and reads every sum out of the returns again."""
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
POL, ALL = 'marked as political, dollars', 'all grants of 2024 to it, dollars'
TOOK, OP, BEF = 'contributions taken in, dollars', 'from Open Philanthropy Action Fund, dollars', 'from Breakthrough Energy Foundation, dollars'

NET0, NET1 = 'net assets at the start of the year, dollars', 'net assets at the end of the year, dollars'
BEAEIN = '<RecipientEIN>853694865<'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def blocks(text, tag):
    return re.findall(f'<{tag}>(.*?)</{tag}>', text, re.S)


def number(text, tag):
    m = re.search(rf'<{tag}>(\d+)</{tag}>', text)
    return int(m[1]) if m else 0


def name(text):
    return html.unescape(re.search(r'<BusinessNameLine1Txt>([^<]*)<', text)[1]).upper()


def check(args):
    G, Y, S, V, E, H = [draw_card.table(n) for n in ('the_2024_list', 'the_three_years', 'the_sentences', 'who_gave', 'every_political_grant', 'the_harris_ads')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    P = [int(r[POL]) for r in G]
    usd = lambda n: f'${int(n):,}'
    need((len(G), len(Y), len(S), len(V), len(E), len(H)) == (6, 3, 14, 6, 12, 3), 'a row is missing')
    need(sum(P) == int(Y[1]['political campaign spending, dollars']) == 11135000, 'the six and their sum')
    took, op = sum(int(r[TOOK]) for r in V), sum(int(r[OP]) for r in V)
    need((took, op) == (156006073, 49983346), 'the givers')
    need(page.startswith("# Bill Gates's climate network put $11 million into election politics in 2024\n") and len(alt) < 1700, 'headline or ALT')
    body = page.split('](CARD.png)', 1)[1]
    no = lambda r: r['saved file'].split('_')[0]
    need(all(f"| {r['who']} | {usd(r[POL])} | {usd(r[ALL])} | \"{r['its own words on its own return for 2024']}\" ([{no(r)}]({r['address']})) |" in body for r in G), 'a row of the six on the page')
    need(all(f"| {r['year']} | {usd(r['political campaign spending, dollars'])} | {usd(r['all grants, dollars'])} | {usd(r[TOOK])} | {usd(r[NET0])} | {usd(r[NET1])} |" in body for r in Y), 'a year on the page')
    need(all(f"| {r['period']} | {usd(r[TOOK])} | {usd(r[OP])} | {usd(r[BEF])} |" in body for r in V), 'a giver on the page')
    need(all(f"| {r['who gave']} | {r['who got it']} | {usd(r['dollars, 2024'])} |" in body for r in H), 'a row of the ads on the page')
    need(all(r['its words'].rstrip('.') in body for r in S if r['key'] not in ('why2023', 'why2025', 'founder', 'network')), 'a passage is wrong below the picture')
    need(f'**{usd(sum(P))} of political campaign spending**' in body and f'{usd(op)} of the {usd(took)}' in body and f'{100*op/took:.0f}%' in body and f'{100*op/took:.0f}%' in limits and all(usd(sum(int(r[BEF]) for r in V)) in x for x in (body, limits)) and f"{usd(int(Y[1]['all grants, dollars'])-sum(P))} of the 2024 grants" in body, 'a sum below the picture')
    need(sum(int(r[BEF]) for r in V) == 4021314 and Y[0][NET1] == Y[1][NET0] == '51499221' and Y[1][NET1] == Y[2][NET0] == '24051781', 'the savings')
    need(all(x in alt and x in page.split('](CARD.png)', 1)[0] for x in [usd(sum(P))]+[usd(v) for v in P]) and all(usd(r['political campaign spending, dollars']) in alt for r in Y), 'a sum in the description')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace')
        for r in S:
            need(flat(r['its words']) in flat(text(r['saved file'])), r['saved file']+': '+r['its words'][:60])
        main = text(Y[1]['saved file'])
        for r in Y:
            key = 'why' if r['year'] == '2024' else 'why'+r['year']
            need(re.findall(r'<ExplanationTxt>([^<]*ENVIRONMENTAL CHAMPIONS[^<]*)<', text(r['saved file'])) == [next(s['its words'] for s in S if s['key'] == key)] == [next(s['its words'] for s in S if s['key'] == 'why')], 'the sentence is the whole entry, word for word, '+r['year'])
            need((number(text(r['saved file']), 'CYContributionsGrantsAmt'), number(text(r['saved file']), 'NetAssetsOrFundBalancesBOYAmt'), number(text(r['saved file']), 'NetAssetsOrFundBalancesEOYAmt')) == (int(r[TOOK]), int(r[NET0]), int(r[NET1])), 'the savings of '+r['year'])
        political = lambda t: sorted((name(b), number(b, 'PaidInternalFundsAmt')) for b in blocks(t, 'Section527PoliticalOrgGrp'))
        given = blocks(main, 'RecipientTable')
        need(sum(number(b, 'CashGrantAmt') for b in given) == number(main, 'CYGrantsAndSimilarPaidAmt') == int(Y[1]['all grants, dollars']), 'all grants of 2024')
        for r, v in zip(G, P):
            need(flat(r['its own words on its own return for 2024']) in flat(text(r['saved file'])), 'own words of '+r['who'])
            n = r['name on the return of Breakthrough Energy Action']
            need((n, v) in political(main), 'an amount of '+n)
            need(sum(number(b, 'CashGrantAmt') for b in given if name(b) == n) == int(r[ALL]), 'the grants to '+n)
        for r in Y:
            t = text(r['saved file'])
            need((number(t, 'PoliticalExpendituresAmt'), number(t, 'CYGrantsAndSimilarPaidAmt')) == (int(r['political campaign spending, dollars']), int(r['all grants, dollars'])), 'the year '+r['year'])
            need(political(t) == sorted((e['name on the return'], int(e['dollars'])) for e in E if e['year'] == r['year']), 'the grants of '+r['year'])
        for r in V:
            need(number(text(r['saved file']), 'CYContributionsGrantsAmt') == int(r[TOOK]), 'taken in, '+r['return for'])
            if int(r['return for']) < 2023:
                need('<PoliticalCampaignActyInd>false<' in text(r['saved file']), 'no political activity, '+r['return for'])
            for f, c in (('saved file of Open Philanthropy Action Fund', OP), ('saved file of Breakthrough Energy Foundation', BEF)):
                rows = blocks(text(r[f]), 'RecipientTable')
                need(rows and sum(number(b, 'CashGrantAmt') for b in rows if BEAEIN in b) == int(r[c]), 'the gift of '+r['return for'])
        for r in H:
            t = text(r['saved file'])
            sums = [v for n, v in political(t) if n == r['who got it'].upper()]+[number(b, 'CashGrantAmt') for b in blocks(t, 'RecipientTable') if name(b) == r['who got it'].upper()]
            need(int(r['dollars, 2024']) in sums, 'the sum for '+r['who got it'])
        need('organization501cTypeTxt="4"' in main and number(text(G[3]['saved file']), 'PoliticalExpendituresAmt') == 400000, 'the legal kind, or what ClearPath Action reports')
        need('PoliticalExpendituresAmt' not in text(G[5]['saved file']), 'the grid group')
        need(not any(re.search(r'GATES', b, re.I) for r in V for b in blocks(text(r['saved file']), 'Form990PartVIISectionAGrp')), 'Gates among the officers')
        print(len(S+G), 'quotations found in their papers, every sum read out of the returns again.')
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
