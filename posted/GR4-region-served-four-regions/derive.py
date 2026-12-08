"""GR4, media grants by the region each grant is labelled as serving: every number counted from data/committed/ by script.

Rules (the figure's): the media grants are the grants on the foundation's list whose exact listed grantee name is classed as a news
outlet, a journalism organisation or another media producer (data/committed/grantee_classification.tsv). Each grant's amount is divided
equally among the regions its column region_served lists (separated by '|'), kept as exact fractions and printed to the cent. Where the
grantee is located is the country the list prints on the grant's own row (column country), placed in a region and a group by the map
below (the figure's map; by my count). A grant is "in the region" when its grantee's country is in the region it is labelled as serving.
Writes, into the folder given (default: this folder): facts.tsv (key, value, how) and rows.tsv (the 524 rows with region_served and
country). Run from anywhere: python3 -I -B derive.py [--out <folder>] [--data <a copy of data/committed>]"""
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import committed_media as C  # noqa: E402

GRANTS = 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee'
# country printed on the grant row -> the region_served label it lies in
REGION_OF = {'United States': 'AMERICA', 'United Kingdom': 'EUROPE', 'Belgium': 'EUROPE', 'Czechia': 'EUROPE', 'Denmark': 'EUROPE', 'France': 'EUROPE',
             'Germany': 'EUROPE', 'Netherlands': 'EUROPE', 'Spain': 'EUROPE', 'Switzerland': 'EUROPE', 'China': 'ASIA', 'India': 'ASIA', 'Japan': 'ASIA',
             'Qatar': 'ASIA', 'Australia': 'OCEANIA', 'Burkina Faso': 'AFRICA', "Côte d'Ivoire": 'AFRICA', 'Ethiopia': 'AFRICA', 'Kenya': 'AFRICA',
             'Mauritius': 'AFRICA', 'Nigeria': 'AFRICA', 'Senegal': 'AFRICA', 'South Africa': 'AFRICA'}
GROUPS = ['Africa', 'United States', 'United Kingdom', 'Other Europe', 'Asia and the Pacific']
DRAWN = ['AMERICA', 'EUROPE', 'AFRICA', 'ASIA']
# groups drawn under AFRICA and ASIA, with how many organisations the figure names in each
NAMED = {('AFRICA', 'Africa'): 4, ('AFRICA', 'United States'): 4, ('AFRICA', 'United Kingdom'): 4, ('AFRICA', 'Other Europe'): 4,
         ('AFRICA', 'Asia and the Pacific'): 2, ('ASIA', 'Asia and the Pacific'): 3, ('ASIA', 'United Kingdom'): 3, ('ASIA', 'United States'): 3,
         ('ASIA', 'Africa'): 1, ('ASIA', 'Other Europe'): 2}


def group(country):
    r = REGION_OF[country]
    return 'Africa' if r == 'AFRICA' else country if country in ('United States', 'United Kingdom') else 'Other Europe' if r == 'EUROPE' else 'Asia and the Pacific'


def cents(x):
    return f'{float(x):.2f}'


def pct4(x):
    return f'{float(x) * 100:.4f}'


def main(out, data=C.DATA):
    media = C.media_grants(data)
    F = C.Facts()
    F.add('media.organisations', len({r['organisation_on_figure'] for r in media}), f'{GRANTS}: count of distinct display_name')
    F.add('media.first_year', min(r['year'] for r in media), f'{GRANTS}: smallest year')
    F.add('media.total_usd', sum(r['amount_usd'] for r in media), f'{GRANTS}: sum of amount_usd')
    for c in sorted({r['grantee_country'] for r in media}):
        F.add(f'map.{c}', f'{REGION_OF[c]} / {group(c)}', 'the figure\'s map of the country printed on the grant row to a region and a group')
    tot, local, cell, orgs, names = defaultdict(Fraction), defaultdict(Fraction), defaultdict(Fraction), defaultdict(Fraction), defaultdict(set)
    for r in media:
        regs = list(dict.fromkeys(x.strip() for x in r['region_served'].split('|') if x.strip()))
        g = group(r['grantee_country'])
        for x in regs:
            part = Fraction(r['amount_usd'], len(regs))
            tot[x] += part
            cell[(x, g)] += part
            orgs[(x, g, r['organisation_on_figure'])] += part
            names[(x, g)].add(r['organisation_on_figure'])
            if REGION_OF[r['grantee_country']] == x:
                local[x] += part
    if sum(tot.values()) != F.values['media.total_usd']:
        raise SystemExit('the equal split does not add up to the total')
    F.add('grants.split', sum(1 for r in media if len({x.strip() for x in r['region_served'].split('|') if x.strip()}) > 1), f'{GRANTS}: rows whose region_served lists more than one region')
    for x in sorted(tot):
        h = f'{GRANTS}: amount_usd divided equally among the regions of region_served, summed where the region is {x}'
        F.add(f'region.{x}.total', cents(tot[x]), h)
        if x in DRAWN:
            F.add(f'region.{x}.in', cents(local[x]), h + ' and the row\'s country lies in it')
            F.add(f'region.{x}.out', cents(tot[x] - local[x]), h + ' and the row\'s country lies outside it')
            F.add(f'region.{x}.share_in', pct4(local[x] / tot[x]), f'region.{x}.in / region.{x}.total, percent')
            F.add(f'region.{x}.share_out', pct4((tot[x] - local[x]) / tot[x]), f'region.{x}.out / region.{x}.total, percent')
    for (x, g), k in NAMED.items():
        key = f'cell.{x}.{g}'
        F.add(key + '.usd', cents(cell[(x, g)]), f'as region.{x}.total, where the row\'s country is in the group {g}')
        F.add(key + '.share', pct4(cell[(x, g)] / tot[x]), f'{key}.usd / region.{x}.total, percent')
        F.add(key + '.organisations', len(names[(x, g)]), f'count of distinct display_name in {key}')
        ranked = sorted(((o, v) for (xx, gg, o), v in orgs.items() if xx == x and gg == g and v), key=lambda t: (-t[1], t[0]))
        for j, (o, v) in enumerate(ranked[:k]):
            F.add(f'{key}.{j + 1}.organisation', o, f'organisation {j + 1} by dollars in {key}')
            F.add(f'{key}.{j + 1}.usd', cents(v), f'as {key}.usd, where display_name = {o}')
    F.add('org.ASIA.United Kingdom.BBC Media Action.usd', cents(orgs[('ASIA', 'United Kingdom', 'BBC Media Action')]), 'as cell.ASIA.United Kingdom.usd, where display_name = BBC Media Action')
    for g in ('Africa', 'United States'):
        F.add(f'org.AFRICA.{g}.MTV Staying Alive Foundation.usd', cents(orgs[('AFRICA', g, 'MTV Staying Alive Foundation')]), f'as cell.AFRICA.{g}.usd, where display_name = MTV Staying Alive Foundation')
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', sorted(media, key=lambda r: (r['date_committed'], r['grant_id'])))
    print(f'derive GR4: {len(F.rows)} facts, {len(media)} grant rows written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
