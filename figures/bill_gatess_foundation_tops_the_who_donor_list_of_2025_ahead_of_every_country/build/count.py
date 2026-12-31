"""count.py --check [--papers FOLDER] : adds up the tables again, compares page, card and limits; with the papers it finds the numbers and words there."""
import argparse, csv, hashlib, html, json, re, subprocess
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise SystemExit('count: FAIL, '+what)


def rows(n):
    with (R/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', s)).replace('\u2019', "'").split())


def spaced(n):
    s = f'{abs(n):,}'.replace(',', ' ')
    return f'({s})' if n < 0 else s


def papers(d, G, C, Y):
    for s in rows('sources.tsv'):
        if s['saved_as']:
            need(sha(d/s['saved_as']) == s['sha256'], 'other bytes: '+s['saved_as'])
    pdf = lambda n: flat(subprocess.run(['pdftotext', '-layout', str(d/n), '-'], check=True, capture_output=True).stdout.decode())
    page = lambda n: flat((d/n).read_text(encoding='utf-8', errors='replace'))
    t = {n: pdf(n) for n in ('who2025.pdf', 'a79_17.pdf', 'a78_inf3.pdf', 'a77_inf2.pdf', 'a76_inf2.pdf', 'gpei_tor.pdf', 'gpei2024.pdf', 'gf2025.pdf', 'unitaid2024.pdf', 'gf_lusaka.pdf', 'who_constitution.pdf')}
    for r in G:
        need(spaced(int(r['usd_main_fund'])) in t['who2025.pdf'], 'WHO list: '+r['giver'])
    for r in C:
        for k, n in (('voluntary_main_fund_usd', 'who2025.pdf'), ('voluntary_side_funds_usd', 'who2025.pdf'), ('dues_usd_part', 'a79_17.pdf'), ('dues_swiss_franc_part', 'a79_17.pdf')):
            need(r[k] == '0' or spaced(int(r[k])) in t[n], f"{r['country']} {k}")
    for r in rows('tables/who_list_2025_both_funds_first_15.tsv'):
        need(r['usd_side_funds'] == '0' or spaced(int(r['usd_side_funds'])) in t['who2025.pdf'], 'side funds: '+r['giver'])
    for r in Y:
        for k in ('gates_foundation_usd', 'united_states_usd', 'germany_usd'):
            need(spaced(int(r[k])) in t[r['paper']], r['year']+' '+k)
    for n, w in (('who2025.pdf', '5 566 571'), ('who2025.pdf', '2 600 004 951'), ('gpei_tor.pdf', 'Gates Foundation: President of Global Development'), ('gpei_tor.pdf', 'Updated March 2026'), ('who_constitution.pdf', 'Each Member shall have one vote in the Health Assembly.'), ('gf_lusaka.pdf', 'BMGF'),
                 ('gpei_tor.pdf', 'Donor Seat(s) for any donor contributing on average U.S. $100 million or more annually.'), ('gpei_tor.pdf', 'The U.S. Government is not permitted to hold the donor seat'),
                 ('gpei2024.pdf', '545.81 6,179.02'), ('gpei2024.pdf', '265.00 4,804.62'), ('gf2025.pdf', '920,143'), ('gf2025.pdf', '3,121,953'),
                 ('unitaid2024.pdf', 'one representative of foundations (represented by the Bill & Melinda Gates Foundation)'), ('gf_lusaka.pdf', 'CEPI, FIND, Gavi, the Global Fund, GFF, and Unitaid')):
        need(w in t[n], n+': '+w)
    for n, w in (('gavi_fund.html', 'As a founding partner of Gavi, the Gates Foundation'), ('gavi.html', 'composed of 28 members'), ('globalfund.html', 'Bill & Melinda Gates Foundation'), ('cepi_apr.html', 'rotating philanthropic investor seat'),
                 ('pmnch.html', 'Gates Foundation'), ('vimc3.html', 'estimates of vaccine impact across the Gavi portfolio'), ('gavi_impact2.html', 'future deaths averted'), ('vimc_letter.html', 'independent and technically sound impact estimates'), ('vimc_letter.html', 'which included funder representatives and independent participants')):
        need(w in page(n), n+': '+w)
    need(re.search(r'10 Gates Foundation .{5,60}? Until successor appointed by Board', page('gavi.html')), 'the seat at Gavi')
    g = (d/'committed.csv').read_text(encoding='utf-8-sig').split('\n')[1:]
    g = {r['GRANT ID']: r for r in csv.DictReader(g)}
    need((g['INV-009125']['AMOUNT COMMITTED'], g['INV-009125']['DATE COMMITTED'], g['INV-034281']['AMOUNT COMMITTED'], g['INV-075345']['AMOUNT COMMITTED'], g['INV-075345']['DATE COMMITTED'], g['INV-075345']['GRANTEE']) == ('5510419', '2016-11', '7347670', '1500000000', '2026-06', 'GAVI Alliance'), 'the three grants')
    need(g['INV-009125']['PURPOSE'] in flat((R/'README.md').read_text(encoding='utf-8')), 'the purpose')
    print('The numbers and words stand in the papers.')


def main():
    a = argparse.ArgumentParser(); a.add_argument('--check', action='store_true'); a.add_argument('--papers', type=Path); a = a.parse_args()
    G, C, Y = rows('tables/who_list_2025_givers_from_20_million.tsv'), rows('tables/every_country_2025_with_dues.tsv'), rows('tables/gates_and_the_united_states_2022_2025.tsv')
    W, H = rows('tables/41_world_health_bodies.tsv'), rows('tables/211_groups_in_official_relations_with_the_who.tsv')
    I = lambda r, k: int(r[k])
    main_fund = [I(r, 'usd_main_fund') for r in G]
    gates = main_fund[0]
    need(G[0]['giver'] == 'Gates Foundation' and gates == 321652415 and main_fund == sorted(main_fund, reverse=True), 'the order')
    need(len(C) == 197 and abs(sum(I(r, 'voluntary_main_fund_usd') for r in C)-873677477) <= 3 and abs(sum(I(r, 'voluntary_side_funds_usd') for r in C)-17998025) <= 2, "the countries' sums against the WHO's totals")
    need((sum(I(r, 'dues_usd_part') for r in C), sum(I(r, 'dues_swiss_franc_part') for r in C)) == (291486190, 256563689), "the dues against the WHO's totals")
    best = max(C, key=lambda r: I(r, 'voluntary_main_fund_usd'))
    need(best['country'] == 'Germany' and I(best, 'voluntary_main_fund_usd') == main_fund[4] < gates/2, 'half of the sum')
    tot = 'all_together_usd_at_0.789_francs_a_dollar'
    for r in C:
        need(round(I(r, 'voluntary_main_fund_usd')+I(r, 'voluntary_side_funds_usd')+I(r, 'dues_usd_part')+I(r, 'dues_swiss_franc_part')/0.789) == I(r, tot), 'sum of '+r['country'])
    top = max(C, key=lambda r: I(r, tot))
    need(top['country'] == 'Germany' and round(I(top, tot)/1e6) == 179 and I(top, tot) < 0.6*gates, 'with dues')
    dues = lambda r: I(r, 'voluntary_main_fund_usd')+I(r, 'dues_usd_part')+I(r, 'dues_swiss_franc_part')/0.789
    first = max(C, key=dues)
    need(first['country'] == 'Germany' and round(dues(first)) == 178437742, 'main fund with dues')
    F = rows('tables/who_list_2025_both_funds_first_15.tsv')
    both, side, by = [I(r, 'usd_both') for r in F], {r['country']: r['voluntary_side_funds_usd'] for r in C}, {r['giver']: r for r in G}
    need(len(F) == 15 and both == sorted(both, reverse=True) and [r['rank'] for r in F] == [str(n) for n in range(1, 16)], 'the order of both funds')
    for r in F:
        need(I(r, 'usd_main_fund')+I(r, 'usd_side_funds') == I(r, 'usd_both') and r['usd_main_fund'] == by[r['giver']]['usd_main_fund'] and (r['kind'] != 'country' or r['usd_side_funds'] == side[r['giver']]), 'both funds of '+r['giver'])
    names = [r['giver'] for r in F]
    need(names[:9] == [r['giver'] for r in G[:9]] and names[9:11] == ['Norway', 'Canada'] and both[0] == 327218986 and both[4] == 141165488 == max(I(r, 'voluntary_main_fund_usd')+I(r, 'voluntary_side_funds_usd') for r in C) < both[0]/2 and round(100*both[4]/both[0]) == 43, 'first nine, tenth and half in both funds')
    need([r['year'] for r in Y if I(r, 'united_states_usd') > I(r, 'gates_foundation_usd')] == ['2022', '2023', '2024'] and round(100*gates/2600004951, 1) == 12.4, 'the years before')
    need(Counter(r['mark'] for r in W) == {'for': 32, 'against': 9} and Counter(r['seat'] for r in W) == {'yes': 6, 'no': 12, 'unclear': 23}, 'the 41 bodies')
    six = [r for r in W if 'L3' in r['where_it_stands']]
    need(len(six) == 6 and all(r['mark'] == 'for' for r in six), 'the six initiatives')
    gavi = [r for r in W if r['body'].startswith('Gavi')][0]
    need(f"${I(gavi, 'paid_2015_2024_usd'):,}" in (R/'README.md').read_text(encoding='utf-8'), 'paid to Gavi')
    need(Counter(r['mark'] for r in H) == {'for': 60, 'against': 151}, 'the 211 groups')
    page, limits, alt = [(R/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    for r in G[:10]:
        need(f"| {r['rank']} | {r['giver']} | {r['kind']} | ${I(r, 'usd_main_fund'):,} |" in page, 'on the page: '+r['giver'])
    for r in F:
        need(f"| {r['rank']} | {r['giver']} | ${I(r, 'usd_main_fund'):,} | {'$'+format(I(r, 'usd_side_funds'), ',') if I(r, 'usd_side_funds') else 'none'} | ${I(r, 'usd_both'):,} |" in page, 'both funds on the page: '+r['giver'])
    need('$178,437,742' in page and 'about $178 million' in alt and 'main fund' in alt, 'dues and fund on the card')
    for r in W:
        need(f"| {r['body']} | {'yes' if r['mark'] == 'for' else 'none on record'}" in page, 'on the page: '+r['body'])
    bars = json.loads((R/'build/card.json').read_text(encoding='utf-8'))['bars']['rows']
    need(len(bars) == 10, 'ten bars')
    for r, b in zip(G, bars):
        v = I(r, 'usd_main_fund')/1e6
        need(abs(b['value']-v) < 1e-6 and b['label'] == f'${v:.1f} million' and b['label'] in alt and bool(b.get('blue')) == (r['kind'] == 'country'), 'bar of '+r['giver'])
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((R/link).exists(), 'local link '+link)
    listed = {}
    for l in (R/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        listed[n] = h
    need(set(listed) == {str(p.relative_to(R)) for p in R.rglob('*') if p.is_file()}-{'MANIFEST.sha256'} and all(sha(R/n) == h for n, h in listed.items()), 'files and manifest')
    if a.papers:
        papers(a.papers, G, C, Y)
    print(f'Gates Foundation ${gates:,}, first country Germany ${I(best, "voluntary_main_fund_usd"):,}, with dues ${I(top, tot):,}. 32 of 41 bodies.\ncount: PASS')


if __name__ == '__main__':
    main()
