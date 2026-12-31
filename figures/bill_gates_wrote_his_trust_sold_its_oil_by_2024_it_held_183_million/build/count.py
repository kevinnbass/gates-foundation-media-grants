"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts the returns again from their raw text."""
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
MV, SUM, ALL, WHOLE = 'market value, dollars', 'oil and gas stock, dollars', 'all stock on the return, dollars', 'whole trust at market value, dollars'
# written apart from the table: beginnings of names, not the names themselves
OIL = re.compile(r'(BP |CHEVRON|EXXON|EQUINOR|INPEX|JAPAN PETRO|TOTAL SA|TOTAL SE|JXTG|TOTALENERG|TUPRAS|SHELL|ROYAL DUTCH|ENI SPA|REPSOL|OMV|GALP|CONOCO|OCCIDENTAL|PETROBRAS|PETROLEO|PETROCHINA|CNOOC|SINOPEC|CHINA PETROL|LUKOIL|GAZPROM|ROSNEFT|ENEOS|IDEMITSU|COSMO ENERGY|WOODSIDE|SANTOS|SUNCOR|HESS|MARATHON|VALERO|PHILLIPS|TULLOW|AKER|PTT|ECOPETROL|RELIANCE)')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^\w$]', '', html.unescape(re.sub(r'<[^>]+>', ' ', t)).lower().replace('’', '').replace("'", ''))


def check(args):
    R, Y, S, N, P = [draw_card.table(n) for n in ('oil_stock_by_year', 'the_five_years', 'the_sentences', 'looked_at_and_left_out', 'inpex_price_and_stake')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    usd = lambda n: f'${int(n):,}'
    body = page.split('](CARD.png)', 1)[1]
    need((len(R), len(Y), len(S), len(N), len(P)) == (30, 6, 22, 26, 5), 'a row is missing')
    A = draw_card.table('oil_stock_end_of_2019')
    sum19 = sum(int(x[MV]) for x in A)
    need(len(A) == 9 and sum19 == 130037937 and all(usd(x[MV]) in body for x in A) and body.count(usd(sum19)) == 2 and usd(sum19) in limits and all('$130.0 million' in x for x in (alt, page.split('](CARD.png)', 1)[0])), 'the end of 2019')
    need(page.startswith('# Gates wrote his trust sold its oil. By 2025 it held $229M.\n') and 'Gates wrote his trust sold its oil. By 2025 it held $229M.' in alt and int(Y[-1][SUM])//10**6 == 229 and len(alt) < 2200, 'headline or ALT')
    for r in Y:
        y = r['end of year']
        have = [int(x[MV]) for x in R if x['end of year'] == y]
        need(sum(have) == int(r[SUM]), 'the sum of '+y)
        need(all(usd(v) in body for v in have) and usd(r[SUM]) in body, 'a value on the page, '+y)
        need(f"| {y} | {usd(r[SUM])} | {int(r['stock lines on the return'])} | {usd(r[WHOLE])} | {100*int(r[SUM])/int(r[WHOLE]):.2f}% |" in body, 'the year on the page, '+y)
        need(all(f'${int(r[SUM])/1e6:.1f} million' in x for x in (alt, page.split('](CARD.png)', 1)[0])), 'a sum in the description, '+y)
    for r in P:
        ink = next(int(x[MV]) for x in R if x['company'] == 'Inpex' and x['end of year'] == r['end of year'])
        price, first = 'US-traded share of Inpex, closing price, dollars', P[0]
        ratio = ink/float(r[price])/(int(first['stake on the return, dollars'])/float(first[price]))
        need(ink == int(r['stake on the return, dollars']) and f'{ratio:.2f}' == r['stake divided by price, 2020 = 1.00'] and f"| ${float(r[price]):.2f} | {usd(ink)} | {ratio:.2f} |" in body, 'Inpex, '+r['end of year'])
    p, s = [float(P[-1][k])/float(P[0][k]) for k in ('US-traded share of Inpex, closing price, dollars', 'stake on the return, dollars')]
    need(all(f'{p:.1f} times' in x and f'{s:.1f} times' in x for x in (alt, page.split('](CARD.png)', 1)[0].replace(' as high', ''), body)) and round(s/p) == 3 and 'about 3 times as many shares' in alt and 'about three times as many shares' in body, 'price against stake')
    bonds_t = draw_card.table('some_bonds_2024')
    need(len(bonds_t) == 6 and all(usd(x['market value at the end of 2024, dollars']) in body for x in bonds_t), 'the bonds on the page')
    need(all(r['its words'].replace('Company ,', 'Company,') in body for r in S), 'a passage is wrong below the picture')
    known = {usd(x[MV]) for x in R} | {usd(x[c]) for x in Y for c in (SUM, WHOLE)} | {usd(v) for x in N for k, v in x.items() if k.startswith('end of')}
    known |= {usd(x['market value at the end of 2024, dollars']) for x in bonds_t} | {usd(x[MV]) for x in A} | {usd(sum19)}
    for n in re.findall(r'\$\d{1,3}(?:,\d{3})+', body+limits):
        need(n in known, 'a number that no table has: '+n)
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
        # the return for 2019 is a PDF: its text, read by the kind of holding at the end of the line
        old = [(m[1].strip(), int(m[2].replace(',', ''))) for m in re.finditer(r'(?m)^ *(\S.*?) +\$ +([\d,]+) +(?:COMMON STOCK|DEPOSITORY RECEIPTS|PREFERRED STOCK)\s*$', text('r2019.txt'))]
        need('For calendar year 2019' in text('r2019.txt') and any(n.startswith('BERKSHIRE HATHAWAY') for n, _ in old) and len(old) > 500, 'the return for 2019')
        need(sorted(x for x in old if OIL.match(x[0])) == sorted((x['name on the return'], int(x[MV])) for x in A), 'the oil and gas stock of 2019')
        names, before, latest = set(), 0, Y[-1]['end of year']
        for r in Y:
            t, y = text(r['saved file']), r['end of year']
            need(f'<TaxPeriodEndDt>{y}-12-31<' in t, 'the year of the return, '+y)
            lines = []
            for b in t.split('<InvestmentsCorporateStockGrp>')[1:]:
                b = b.split('</InvestmentsCorporateStockGrp>')[0]
                n = re.search(r'<StockNm>([^<]*)<', b)
                lines.append((html.unescape(n[1]) if n else '', int(re.search(r'<EOYFMVAmt>(\d+)<', b)[1])))
            before = len(names)
            names |= {n for n, _ in lines if n}
            need(any(n.startswith('BERKSHIRE HATHAWAY') for n, _ in lines), 'control: Berkshire Hathaway, '+y)
            need(sum(v for _, v in lines) == int(r[ALL]) == int(re.search(r'<CorporateStockEOYFMVAmt>(\d+)<', t)[1]), 'the whole stock list adds up, '+y)
            need(len(lines) == int(r['stock lines on the return']) and int(re.search(r'<FMVAssetsEOYAmt>(\d+)<', t)[1]) == int(r[WHOLE]), 'lines or the whole trust, '+y)
            need(sorted(x for x in lines if OIL.match(x[0])) == sorted((x['name on the return'], int(x[MV])) for x in R if x['end of year'] == y), 'the oil and gas stock of '+y)
            for x in N:
                need(sum(v for n, v in lines if n == x['name on the return']) == int(x[f'end of {y}, dollars']), 'left out: '+x['name on the return'])
        need(latest == '2025' and before == 1243 and len(names) == 1243+89 and len({n for n, _ in lines}) == 612, f'names on the lists: {before}, {len(names)}')
        now = re.sub(r'\s+', '', text(Y[-1]['saved file']))
        need('WILLIAMHGATESIII' in now and now.count('<TitleTxt>TRUSTEE') == now.count('<TitleTxt>TRUSTEEANDCEO<') == 1 and '<SignatureDt>2026-11-13<' in now, 'the trustee of 2025')
        need(not re.search(r'(?i)<[^>]*(?:shares|quantity|units)[^>]*>', text(Y[-1]['saved file']).split('<InvestmentsCorporateStockGrp>', 1)[1].rsplit('</InvestmentsCorporateStockGrp>', 1)[0]), 'no number of shares on the list of 2025')
        t = re.sub(r'\s+', '', text(Y[-2]['saved file']))
        need('WILLIAMHGATESIII' in t and '<TitleTxt>TRUSTEEANDCEO<' in t and t.count('<TitleTxt>TRUSTEE<') == 1 and 'END10012024' in t, 'the trustees')
        for y in Y[-2:]:
            bonds = re.findall(r'<BondNm>([^<]*)<', text(y['saved file']))
            need(all(any(n.startswith(k) for n in bonds) for k in ('BP CAP', 'CHEVRON', 'OCCIDENTAL')) and all(x['name on the return'] in bonds for x in bonds_t), 'the bonds of LIMITS.md, '+y['end of year'])
        for x in bonds_t:
            need(sum(int(v) for n, v in re.findall(r'<BondNm>([^<]*)</BondNm>.*?<EOYFMVAmt>(\d+)<', text(Y[-2]['saved file']), re.S) if n == x['name on the return']) == int(x['market value at the end of 2024, dollars']), 'bond: '+x['company'])
        need(text('citi_actions.html').count('Ratio Change') == 2, 'the changes of the US share')
        need(not re.search(r',911663695,2019', text('irs_index_rows.txt')) and '911663695,' in text('irs_index_rows.txt'), 'no return for 2019 in the IRS lists')
        for r in P:
            need(any(l.startswith('IPXHY|'+r['last trading day']) and l.split('|')[5] == r['US-traded share of Inpex, closing price, dollars'] for l in text('inpex_us_share_prices.txt').splitlines()), 'a price')
        need('Creative Commons Attribution 4.0 International' in text('commons_file_page.html'), 'the license of the photo')
        print(len(S), 'quotations found in their papers, seven returns counted again.')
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
