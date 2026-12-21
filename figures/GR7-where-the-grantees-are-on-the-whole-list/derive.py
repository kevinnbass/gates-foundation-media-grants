"""GR7. Recount the public commitment table by grant and region, offline.

Python 3.10+. Run python3 -I -B derive.py --repo REPOSITORY --out NEW_FOLDER.
Only the public table supplies grant values. GR4 is a fixed control population.
"""
import argparse
import ast
import csv
import hashlib
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRANTS = 'data/committed/grants_committed.tsv'
SOURCE = 'data/committed/SOURCE.tsv'
GR4 = 'posted/GR4-region-served-four-regions/'
MAP = 'input/country_region_map.tsv'
REGIONS = ('AFRICA', 'AMERICA', 'ASIA', 'EUROPE', 'GLOBAL', 'OCEANIA')
US, UK, CH = 'United States', 'United Kingdom', 'Switzerland'
GROUPS = ('Africa', US, 'Europe', 'Other', 'Unknown')
BASES = ('equal_split', 'africa_only', 'multi_split', 'full_grant')
TABLES = ('facts.tsv', 'rows.tsv', 'by_group.tsv', 'by_country.tsv', 'by_recipient.tsv',
          'sensitivity.tsv', 'gr4_control.tsv')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read_tsv(content):
    stream = io.StringIO(content.decode('utf-8'), newline='')
    reader = csv.DictReader(stream, delimiter='\t', strict=True)
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), 'invalid header')
    for row in reader:
        require(None not in row and None not in row.values(), f'field count line {reader.line_num}')
        yield row


def tsv(fields, rows):
    target = io.StringIO(newline='')
    writer = csv.writer(target, delimiter='\t', lineterminator='\n')
    writer.writerow(fields.split())
    writer.writerows(rows)
    return target.getvalue().encode('utf-8')


def sha(content):
    return hashlib.sha256(content).hexdigest()


def check_pin(meta, content):
    require(len(content) == int(meta['bytes']) and sha(content) == meta['sha256'],
            'input changed: ' + meta['path'])


def inputs(repo):
    roots = {'repo': repo, 'entry': HERE}
    content = {}
    for row in read_tsv((HERE / 'input/pins.tsv').read_bytes()):
        path = row['path']
        require(path not in content, 'duplicate input')
        content[path] = (roots[row['base']] / path).read_bytes()
        check_pin(row, content[path])
    require(set(content) == {GRANTS, SOURCE, MAP, GR4+'rows.tsv', GR4+'facts.tsv', GR4+'derive.py'},
            'wrong input list')
    return content


def decimal(amount, places=2):
    """Round the positive rational once, half up, without binary floating point."""
    amount = F(amount)
    require(amount >= 0 and places > 0, 'expected nonnegative amount and positive precision')
    scale = 10 ** places
    value, remainder = divmod(amount.numerator * scale, amount.denominator)
    whole, fraction = divmod(value + (2 * remainder >= amount.denominator), scale)
    return f'{whole}.{fraction:0{places}d}'


def country_map(data):
    # Read only the literal REGION_OF dictionary from the reference. Never execute it.
    module = ast.parse(data[GR4+'derive.py'])
    original, = [ast.literal_eval(n.value) for n in module.body if isinstance(n, ast.Assign)
                 and any(getattr(k, 'id', '') == 'REGION_OF' for k in n.targets)]
    result = {}
    for row in read_tsv(data[MAP]):
        country, location = row['country_as_printed'], row['region_label_it_lies_in']
        require(country and country not in result and location in REGIONS and location != 'GLOBAL',
                f'invalid map row for {country}')
        require(row['in_gr4_map'] == ('yes' if country in original else 'no'), 'GR4 membership')
        result[country] = location
    require(original.items() <= result.items(), 'GR4 map conflict')
    return result


def group(country, location):
    if not country:
        return 'Unknown'
    if country == US:
        return US
    return location.title() if location in ('AFRICA', 'EUROPE') else 'Other'


def labels(text):
    result = tuple(dict.fromkeys(v.strip() for v in text.split('|') if v.strip()))
    require(result and set(result) <= set(REGIONS), f'unknown or empty region: {text}')
    return result


@dataclass(frozen=True)
class Count:
    n: int = 0
    whole: int = 0
    usd: F = F(0)

    def __add__(self, other):
        return Count(self.n + other.n, self.whole + other.whole, self.usd + other.usd)

    def __sub__(self, other):
        return Count(self.n - other.n, self.whole - other.whole, self.usd - other.usd)


MEASURES = ('grants whole_commitments_usd usd_exact usd share_exact pct_4 pct_1 '
            'denominator_grants denominator_usd_exact denominator_usd')


def measure(cell, total):
    require(0 <= cell.n <= total.n and 0 <= cell.usd <= total.usd and total.usd > 0, 'bad share')
    share = cell.usd / total.usd
    return (cell.n, cell.whole, cell.usd, decimal(cell.usd), share, decimal(100 * share, 4),
            decimal(100 * share, 1), total.n, total.usd, decimal(total.usd))


def grant_rows(content, mapping, media, regions, recipients):
    """One row per source ID, including every row with zero Africa allocation."""
    seen, countries = set(), set()
    for number, r in enumerate(read_tsv(content), 2):
        key, name, country = r['grant_id'], r['grantee'], r['country']
        require(key and key not in seen, f'duplicate or missing grant ID at {number}')
        seen.add(key)
        require(not country or country in mapping, f'unmapped country at {key}')
        countries.add(country)
        location = mapping.get(country, '')
        amount = int(r['amount_usd'])
        require(amount > 0 and str(amount) == r['amount_usd'], f'bad commitment at {key}')
        regions_served = labels(r['region_served'])
        part = F(amount, len(regions_served))
        share = Count(1, amount, part)
        if key in media:
            for k, field in [('date', 'date_committed'), ('grantee', 'grantee_as_listed'),
                             ('country', 'grantee_country'), ('region_served', 'region_served'),
                             ('amount_usd', 'amount_usd'), ('division', 'division')]:
                require(r[k] == media[key][field], f'GR4 row mismatch {key} {k}')
        regions['whole_list', 'ALL'][country] += Count(1, amount, F(amount))
        for region in regions_served:
            regions['whole_list', region][country] += share
            if key in media:
                regions['gr4', region][country] += share
        africa = 'AFRICA' in regions_served
        basis = 'africa_only' if len(regions_served) == 1 else 'multi_split'
        if africa:
            pair = (name, country)
            recipients['equal_split'][pair] += share
            recipients[basis][pair] += share
            recipients['full_grant'][pair] += Count(1, amount, F(amount))
        yield (key, number, r['date'], name, country, r['region_served'], amount, len(regions_served),
               part, part if africa else 0, location, group(country, location) if africa else '',
               basis if africa else 'absent', 'yes' if key in media else 'no')
    require(set(media) <= seen, 'GR4 grant ID missing')
    require(countries - {''} == mapping.keys(), 'country map and observed countries differ')


def geography_tables(recipients, mapping, regions):
    controls = {'whole_list': regions['whole_list', 'ALL'], 'gr4_split': regions['gr4', 'AFRICA']}
    groups, countries, names, checks = [], [], [], []
    for basis in (*BASES, *controls):
        pairs = recipients.get(basis, {})
        by_country, by_group = defaultdict(Count), defaultdict(Count)
        if basis in controls:
            by_country.update(controls[basis])
        for (name, country), item in pairs.items():
            by_country[country] += item
        total = sum(by_country.values(), Count())
        for country, item in by_country.items():
            by_group[group(country, mapping.get(country))] += item
        if basis == 'equal_split':
            require(by_country == regions['whole_list', 'AFRICA'], 'Africa shares disagree with the region rollup')
        require(sum((by_group[g] for g in GROUPS), Count()) == total, 'groups do not partition')
        for g in GROUPS:
            groups.append((basis, g, *measure(by_group[g], total)))
        places = Counter()
        for country in sorted([*mapping, ''], key=lambda c: (-by_country[c].usd, c)):
            loc = mapping.get(country, '')
            g = group(country, loc)
            rank = group_rank = ''
            if country and by_country[country].n:
                places['all'] += 1
                places[g] += 1
                rank, group_rank = places['all'], places[g]
            countries.append((basis, rank, group_rank, country, loc, g, *measure(by_country[country], total)))
        places.clear()
        for (name, country), item in sorted(pairs.items(), key=lambda kv: (-kv[1].usd, kv[0])):
            g = group(country, mapping.get(country))
            rank = group_rank = combined_rank = ''
            if name:
                places['all'] += 1
                places[g] += 1
                rank, group_rank = places['all'], places[g]
                if g in (US, 'Europe'):
                    places['us_europe'] += 1
                    combined_rank = places['us_europe']
            names.append((basis, rank, group_rank, combined_rank, name, country, g, *measure(item, total)))
        combined = by_group[US] + by_group['Europe']
        ch, blank = by_country[CH], by_country['']
        for label, item, denom in [
                ('total', total, total),
                ('us_europe', combined, total),
                ('switzerland', ch, total),
                ('us_europe_less_switzerland', combined - ch, total),
                ('us_europe_exclude_swiss_rows', combined - ch, total - ch),
                ('country_missing', blank, total),
                ('other_plus_unknown', by_group['Other'] + blank, total),
                ('africa_if_missing_all_african', by_group['Africa'] + blank, total),
                ('africa_known_countries_only', by_group['Africa'], total - blank),
                ('us_europe_known_countries_only', combined, total - blank)]:
            checks.append((basis, label, *measure(item, denom)))
    return {
        'by_group.tsv': tsv('basis group ' + MEASURES, groups),
        'by_country.tsv': tsv('basis rank group_rank country country_region group ' + MEASURES, countries),
        'by_recipient.tsv': tsv('basis rank group_rank us_europe_rank grantee country group ' + MEASURES, names),
        'sensitivity.tsv': tsv('basis comparison ' + MEASURES, checks),
    }


def gr4_summary(data, mapping, media, regions):
    """Use the published GR4 row IDs, without a fresh classification of media names."""
    reference = {r['key']: r['value'] for r in read_tsv(data[GR4+'facts.tsv'])}
    output = []

    def compare(key, exact, places=None):
        result = str(exact) if places is None else decimal(exact, places)
        require(result == reference[key], f'GR4 comparison {key}: {result} vs {reference[key]}')
        output.append((key, exact, result, reference[key]))

    compare('media.total_usd', sum(int(r['amount_usd']) for r in media.values()))
    compare('grants.split', sum(len(labels(r['region_served'])) > 1 for r in media.values()))
    for region in REGIONS:
        values = regions['gr4', region]
        total = sum(item.usd for item in values.values())
        local = sum(item.usd for c, item in values.items() if mapping[c] == region)
        compare(f'region.{region}.total', total, 2)
        if region not in ('GLOBAL', 'OCEANIA'):
            for label, usd in [('in', local), ('out', total - local)]:
                compare(f'region.{region}.{label}', usd, 2)
                compare(f'region.{region}.share_{label}', 100 * usd / total, 4)
        if region in ('AFRICA', 'ASIA'):
            groups = defaultdict(F)
            for c, item in values.items():
                g = ('Africa' if mapping[c] == 'AFRICA' else c if c in (US, UK)
                     else 'Other Europe' if mapping[c] == 'EUROPE' else 'Asia and the Pacific')
                groups[g] += item.usd
            for g in sorted(groups):
                compare(f'cell.{region}.{g}.usd', groups[g], 2)
                compare(f'cell.{region}.{g}.share', 100 * groups[g] / total, 4)
    return tsv('key exact_value derived published', output)


def facts(rows, tables, updated):
    africa = [r for r in rows if r[9]]
    media = [r for r in rows if r[13] == 'yes']
    facts = [('list.updated', updated, 'data/committed/SOURCE.tsv, heading of the saved download')]
    for key, records, desc in [('list', rows, 'all grants'), ('africa', africa, 'grants listing AFRICA'),
                               ('gr4', media, 'all GR4 media grants')]:
        def add(field, value, how):
            facts.append((key + '.' + field, value, 'rows.tsv, ' + desc + ', ' + how))
        add('grants', len(records), 'count of grant IDs')
        add('committed_usd', sum(r[6] for r in records), 'sum of the full commitments before splitting')
        add('first_date', min(r[2] for r in records), 'earliest commitment month')
        add('last_date', max(r[2] for r in records), 'latest commitment month')
        add('names', len({r[3] for r in records if r[3]}), 'distinct nonempty grantee names as printed')
        add('countries', len({r[4] for r in records if r[4]}), 'distinct nonempty country labels')
        add('blank_country', sum(not r[4] for r in records), 'count without a country')
        add('blank_grantee', sum(not r[3] for r in records), 'count without a grantee name')
        add('blank_country_usd', sum(r[6] for r in records if not r[4]), 'full commitments without a country')
        add('multiple_regions', sum(r[7] > 1 for r in records), 'count with several region labels')
    keys = dict(zip(GROUPS, ('africa', 'us', 'europe', 'other', 'unknown')))
    for table, label in [('by_group.tsv', 'group'), ('sensitivity.tsv', 'comparison')]:
        for row in read_tsv(tables[table]):
            base, name = row['basis'], row[label]
            prefix = base + '.' + keys.get(name, name)
            for field in ('grants', 'whole_commitments_usd', 'usd_exact', 'usd', 'share_exact', 'pct_4', 'pct_1'):
                facts.append((prefix + '.' + field, row[field], f'{table}, {base}, {name}, {field}'))
    for row in read_tsv(tables['by_recipient.tsv']):
        if row['basis'] == 'equal_split' and row['rank'] and int(row['rank']) <= 10:
            for field in ('grantee', 'country', 'grants', 'usd_exact', 'usd', 'pct_1'):
                facts.append((f"equal_split.rank.{row['rank']}.{field}", row[field],
                              f"by_recipient.tsv, equal_split, rank {row['rank']} by allocated USD, {field}"))
    require(len({key for key, _, _ in facts}) == len(facts), 'duplicate fact key')
    return tsv('key value how', facts)


def derive(data):
    mapping = country_map(data)
    source, = read_tsv(data[SOURCE])
    updated = source['updated_line'].strip('"')
    gr4 = list(read_tsv(data[GR4+'rows.tsv']))
    media = {r['grant_id']: r for r in gr4}
    require(len(media) == len(gr4), 'duplicate GR4 ID')
    regions = defaultdict(lambda: defaultdict(Count))
    recipients = defaultdict(lambda: defaultdict(Count))
    rows = list(grant_rows(data[GRANTS], mapping, media, regions, recipients))
    for scope, amount in [('whole_list', sum(r[6] for r in rows)),
                          ('gr4', sum(int(r['amount_usd']) for r in gr4))]:
        split_sum = sum(cell.usd for region in REGIONS for cell in regions[scope, region].values())
        require(split_sum == amount, f'allocations do not sum to commitments for {scope}')
    for pair, item in recipients['equal_split'].items():
        require(item == sum((recipients[b].get(pair, Count()) for b in ('africa_only', 'multi_split')), Count()),
                'single and multiple allocations do not sum to equal split')
    tables = geography_tables(recipients, mapping, regions)
    tables['gr4_control.tsv'] = gr4_summary(data, mapping, media, regions)
    tables['rows.tsv'] = tsv('grant_id source_record date_committed grantee country region_served '
                             'amount_usd region_count per_label_usd_exact africa_usd_exact country_region '
                             'africa_group africa_scope in_gr4', rows)
    tables['facts.tsv'] = facts(rows, tables, updated)
    require(set(tables) == set(TABLES), 'missing tables')
    return tables


def write_tables(out, tables):
    out.mkdir(parents=True, exist_ok=False)
    for name in TABLES:
        with (out / name).open('xb') as handle:
            handle.write(tables[name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=HERE.parents[1],
                        help='Root of gates-foundation-media-grants')
    parser.add_argument('--out', type=Path, required=True, help='A new output folder')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('choose a new output folder')
    result = derive(inputs(args.repo))
    write_tables(args.out, result)
    for name in TABLES:
        print(name, len(result[name].splitlines()) - 1, sha(result[name]))
    print('DERIVED')


if __name__ == '__main__':
    main()
