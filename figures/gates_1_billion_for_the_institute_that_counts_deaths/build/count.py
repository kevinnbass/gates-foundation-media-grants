"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
G, W, S = rd('tables/the_grants.tsv'), rd('tables/words.tsv'), rd('sources.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
usd = lambda rows: sum(int(g['usd_committed']) for g in rows)
mil = lambda v: f'${v / 1e6:,.1f} million'
core = [g for g in G if g['why_it_is_here'] == 'core grant']; named = [g for g in G if g['why_it_is_here'] == 'names the institute or its study']; fits = [g for g in G if g['why_it_is_here'] == 'fits, and does not name it']
ok(len(core) == 3 and len(core + named + fits) == len(G) and len({g['grant_id'] for g in G}) == len(G), 'three core grants, no grant twice')
ok(all(re.search(r'\bIHME\b|health metrics and evaluation|burden of disease|\bGBD\b', g['purpose'] + ' ' + g['grantee'], re.I) for g in named), 'every named grant names it')
strict, wide = core + named, G
third = usd(strict) - int(next(g for g in G if g['grant_id'] == 'INV-008166')['usd_committed']) + 279_000_000
fourth = third + usd(fits)
ok(min(usd(strict), usd(wide), fourth) > 1e9 and 0.99e9 < third < 1e9, 'more than $1 billion on the list, both ways')
for t_, n_, v_ in (('names the institute or its study', len(strict), usd(strict)), ('fit and do not name it', len(wide), usd(wide)), ("in place of the sum on today's list, without the four", len(strict), third), ("in place of the sum on today's list, with the four", len(wide), fourth)): ok(f'{t_} | {n_} | {mil(v_)} |' in R, 'cut: ' + t_)
ok(R.count(f"{len(strict)} grants on the foundation's own list, {mil(usd(strict))}, are") == 1, 'the first paragraph')
ok(f'{len(strict)} grants, {mil(usd(strict))}, name the institute' in L and f'which makes {len(wide)} grants and {mil(usd(wide))}' in L and len(fits) == 4, 'both cuts in LIMITS')
ok(f'add up to {mil(usd(core))}' in R, 'the three core grants')
D = {g['grant_id']: g for g in G}
for k, m in (('OPP48046', 'May 2007'), ('INV-008166', 'November 2016'), ('INV-022952', 'October 2020'), ('INV-100191', 'July 2026')):
    g = D[k]; ok(re.search(re.escape(f'| [{m}](') + r'[^)]+' + re.escape(f') | ${int(g["usd_committed"]):,} | "{g["purpose"]}" | {g["division"]} |'), R), 'row ' + m)
ok('Communications' in D['INV-022952']['division'] and 'Communications' in D['INV-100191']['division'] and len(D['INV-100191']['division'].split('; ')) == 4, 'four divisions, one of them Communications')
B = rd('tables/not_in_any_sum.tsv')[0]
ok(B['grant_id'] not in {g['grant_id'] for g in G} and f"October 2016, ${int(B['usd_committed']):,} to the {B['grantee']}, " in R and B['month'] == '2016-10' and third + int(B['usd_committed']) > 1.2e9, 'the building')
have = [B['purpose']] + [w['words'].rstrip('.') for w in W] + [g['purpose'].rstrip('.') for g in G]
for n, t in (('README', R), ('LIMITS', L)):
    for line in t.splitlines():
        if line.startswith('!['): continue
        for q in re.findall(r'"([^"]+)"', line): ok(any(q.rstrip('.') in h for h in have), n + ' has a quotation that no table has: ' + q[:60])
for w in W: ok(w['words'].rstrip('.') in R + L or any(w['words'].rstrip('.') in g['purpose'] for g in G), 'not on the page: ' + w['id'])
ids = {s['source_id'] for s in S}
ok({w['source_id'] for w in W} <= ids and all(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R for s in S), 'every source has its hash and its link')
print(len(strict), 'grants,', mil(usd(strict)) + ', or', mil(third) + ',', len(wide), 'grants,', mil(usd(wide)))
print('count: PASS')
