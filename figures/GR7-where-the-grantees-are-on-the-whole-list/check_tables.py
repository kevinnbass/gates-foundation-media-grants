"""Rebuild the GR7 tables and check them again in integer sixtieths of a dollar.

Run python3 -I -B check_tables.py [--repo ROOT] [--self-test] from any folder.
Reads the published files and writes nothing. The self-test changes a grant in memory.
"""
import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import derive as D

BASES = ('equal_split', 'africa_only', 'multi_split', 'full_grant', 'whole_list', 'gr4_split')
CATEGORIES = ('Africa', 'United States', 'Europe', 'Other', 'Unknown')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(raw):
    return csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), delimiter='\t', strict=True)


def compare(actual, expected):
    check(set(actual) == set(expected) == set(D.TABLES), 'table list differs')
    changed = [name for name in D.TABLES if actual[name] != expected[name]]
    check(not changed, 'different files: ' + ', '.join(changed))


def number(num, denom, places=2):
    return str((Decimal(num) / Decimal(denom)).quantize(Decimal(1).scaleb(-places),
                                                       rounding=ROUND_HALF_UP))


def category(country, mapping):
    if not country:
        return 'Unknown'
    if country == 'United States':
        return country
    return {'EUROPE': 'Europe', 'AFRICA': 'Africa'}.get(mapping[country], 'Other')


def update(cell, full, units):
    cell[0] += 1
    cell[1] += full
    cell[2] += units


def recount(data, tables):
    """Re-read every row without the derivation's grouping, label or rounding functions."""
    map_rows = list(rows(data[D.MAP]))
    mapping = {r['country_as_printed']: r['region_label_it_lies_in'] for r in map_rows}
    original = {r['key'][4:]: r['value'].split(' / ')[0] for r in rows(data[D.GR4+'facts.tsv'])
                if r['key'].startswith('map.')}
    check({r['country_as_printed']: r['region_label_it_lies_in'] for r in map_rows
           if r['in_gr4_map'] == 'yes'} == original, 'GR4 country controls differ')
    media = {r['grant_id'] for r in rows(data[D.GR4+'rows.tsv'])}
    cells = defaultdict(lambda: [0, 0, 0])
    categories = {c: category(c, mapping) for c in ('', *mapping)}
    ids = set()
    for pos, (r, actual) in enumerate(zip(rows(data[D.GRANTS]), rows(tables['rows.tsv']), strict=True), 2):
        key, country, name = r['grant_id'], r['country'], r['grantee']
        check(key and key not in ids, f'duplicate grant {key}')
        ids.add(key)
        category_name = categories[country]
        parts = {x.strip() for x in r['region_served'].split('|')} - {''}
        check(1 <= len(parts) <= 6, f'bad region count {key}')
        amount = int(r['amount_usd'])
        units = amount * (60 // len(parts))
        africa = 'AFRICA' in parts
        sub = 'africa_only' if len(parts) == 1 else 'multi_split'
        check([actual[k] for k in ('grant_id', 'grantee', 'country', 'region_served', 'amount_usd')] ==
              [r[k] for k in ('grant_id', 'grantee', 'country', 'region_served', 'amount_usd')],
              f'grant identity {key}')
        check((actual['date_committed'], int(actual['source_record']), int(actual['region_count']),
               actual['country_region'], actual['africa_group'], actual['africa_scope'], actual['in_gr4']) ==
              (r['date'], pos, len(parts), mapping.get(country, ''), category_name if africa else '',
               sub if africa else 'absent', 'yes' if key in media else 'no'), f'grant classification {key}')
        check(Fraction(actual['per_label_usd_exact']) * 60 == units and
              Fraction(actual['africa_usd_exact']) * 60 == (units if africa else 0), f'grant share {key}')
        amounts = {'whole_list': amount * 60}
        if africa:
            amounts.update({'equal_split': units, sub: units, 'full_grant': amount * 60})
            if key in media:
                amounts['gr4_split'] = units
        for basis, value in amounts.items():
            update(cells[basis, 'group', category_name], amount, value)
            update(cells[basis, 'country', country], amount, value)
            if basis not in ('whole_list', 'gr4_split'):
                update(cells[basis, 'recipient', (name, country)], amount, value)
    check(media <= ids, 'missing media control rows')
    print(f'Grant IDs and allocations match for {len(ids)} source rows, including {len(media)} GR4 controls.')
    for basis in BASES:
        for group in CATEGORIES:
            cells.setdefault((basis, 'group', group), [0, 0, 0])
        for c, group in categories.items():
            cell = cells[basis, 'country', c]
            in_either = group in ('Europe', 'United States')
            conditions = {
                'total': True,
                'us_europe': in_either,
                'switzerland': c == 'Switzerland',
                'us_europe_less_switzerland': in_either and c != 'Switzerland',
                'us_europe_exclude_swiss_rows': in_either and c != 'Switzerland',
                'country_missing': not c,
                'other_plus_unknown': group in ('Other', 'Unknown'),
                'africa_if_missing_all_african': group in ('Africa', 'Unknown'),
                'africa_known_countries_only': group == 'Africa',
                'us_europe_known_countries_only': in_either,
            }
            for label, include in conditions.items():
                aggregate = cells[basis, 'comparison', label]
                if include:
                    for i, value in enumerate(cell):
                        aggregate[i] += value
    return cells, categories


def check_measures(row, expected, denom, description):
    n, full, units = expected
    d, _, total = denom
    check((int(row['grants']), int(row['whole_commitments_usd']), int(row['denominator_grants'])) ==
          (n, full, d), 'count or full commitment ' + description)
    check(Fraction(row['usd_exact']) * 60 == units and Fraction(row['denominator_usd_exact']) * 60 == total
          and Fraction(row['share_exact']) * total == units, 'exact amount or share ' + description)
    check((row['usd'], row['denominator_usd'], row['pct_4'], row['pct_1']) ==
          (number(units, 60), number(total, 60), number(100 * units, total, 4), number(100 * units, total, 1)),
          'decimal amount or share ' + description)


def check_rollups(tables, cells, categories):
    observed = set()
    for label, path in [('group', 'by_group.tsv'), ('country', 'by_country.tsv'),
                        ('recipient', 'by_recipient.tsv'), ('comparison', 'sensitivity.tsv')]:
        ranks = Counter()
        previous = {}
        for row in rows(tables[path]):
            basis = row['basis']
            key = (row['grantee'], row['country']) if label == 'recipient' else row[label]
            identity = basis, label, key
            check(identity in cells and identity not in observed, f'group key {identity}')
            observed.add(identity)
            denom = cells[basis, 'comparison', 'total']
            if label == 'comparison' and key.endswith(('_exclude_swiss_rows', '_known_countries_only')):
                target = 'Switzerland' if key.endswith('_exclude_swiss_rows') else ''
                denom = [x - y for x, y in zip(denom, cells[basis, 'country', target], strict=True)]
            check_measures(row, cells[identity], denom, str(identity))
            if label not in ('country', 'recipient'):
                continue
            g = categories[row['country']]
            check(g == row['group'], f'group mismatch {identity}')
            order = -cells[identity][2], key
            if basis in previous:
                check(previous[basis] < order, f'sort or tie order {identity}')
            previous[basis] = order
            named = bool(row['grantee' if label == 'recipient' else 'country']) and int(row['grants']) > 0
            applicable = {'rank': 'all', 'group_rank': g}
            if label == 'recipient':
                applicable['us_europe_rank'] = 'both' if g in ('United States', 'Europe') else ''
            for column, subset in applicable.items():
                if subset and named:
                    ranks[basis, subset] += 1
                check(row[column] == (str(ranks[basis, subset]) if named and subset else ''),
                      f'rank mismatch {identity} {column}')
    check(observed == cells.keys(), 'missing aggregation rows')
    print(f'Integer sixtieths reproduce the counts, amounts, shares and ranks of {len(observed)} rows.')


def changed_grant(raw):
    header, first, rest = raw.split(b'\n', 2)
    fields = first.split(b'\t')
    col = header.split(b'\t').index(b'amount_usd')
    fields[col] = str(int(fields[col]) + 1).encode('ascii')
    return b'\n'.join([header, b'\t'.join(fields), rest])


def verify(repo, self_test=False):
    data = D.inputs(repo)
    expected = {name: (HERE / name).read_bytes() for name in D.TABLES}
    if self_test:
        print('Self-test increases the first grant by one dollar in memory.')
        data[D.GRANTS] = changed_grant(data[D.GRANTS])
    compare(D.derive(data), expected)
    print(f'All {len(expected)} derived tables match byte for byte.')
    check_rollups(expected, *recount(data, expected))
    control = list(rows(expected['gr4_control.tsv']))
    check(control and all(r['derived'] == r['published'] for r in control), 'GR4 mismatch')
    print(f'{len(control)} GR4 region comparisons match the published values.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=HERE.parents[1])
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    try:
        verify(args.repo, args.self_test)
    except (ValueError, OSError, KeyError, csv.Error, ArithmeticError) as error:
        print(error)
        print('NOT REPRODUCED')
        return 1
    print('REPRODUCED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
