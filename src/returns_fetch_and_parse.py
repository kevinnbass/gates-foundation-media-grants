"""Read the grant entries of the listed public IRS returns."""

import argparse
from collections import Counter
from html import unescape
from pathlib import Path
import re
import shutil
import sys
from tempfile import mkdtemp
from urllib.request import urlopen

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tables import read_tsv, write_tsv

MASTER_FIELDS = ('source', 'object_id', 'tax_year', 'row', 'recipient_name',
                 'recipient_city', 'recipient_state', 'recipient_zip', 'grant_amount',
                 'grant_purpose', 'purpose_source')


def tag(text, name):
    match = re.search(rf'<{name}(?:\s[^>]*)?>(.*?)</{name}>', text, re.S)
    return unescape(match[1].strip()) if match else ''


def parse(path):
    text = path.read_text(encoding='utf-8', errors='replace')
    header = {
        'ein': tag(text, 'EIN'),
        'end': tag(text, 'TaxPeriodEndDt'),
        'total': tag(text, 'TotalGrantOrContriPdDurYrAmt'),
    }
    rows = []
    for group in re.findall(r'<GrantOrContributionPdDurYrGrp>(.*?)</GrantOrContributionPdDurYrGrp>', text, re.S):
        rows.append({
            'recipient_name': tag(group, 'BusinessNameLine1Txt') or tag(group, 'RecipientPersonNm'),
            'name_line2': tag(group, 'BusinessNameLine2Txt'),
            'recipient_city': tag(group, 'CityNm'),
            'recipient_state': tag(group, 'StateAbbreviationCd') or tag(group, 'ProvinceOrStateNm'),
            'recipient_zip': tag(group, 'ZIPCd') or tag(group, 'ForeignPostalCd'),
            'country': tag(group, 'CountryCd'),
            'grant_amount': tag(group, 'Amt'),
            'grant_purpose': tag(group, 'GrantOrContributionPurposeTxt'),
        })
    return header, rows


def project(year, object_id, rows):
    """Apply the column and source conventions of the published input table."""
    repeated = Counter()
    for i, row in enumerate(rows, 1):
        key = row['recipient_name'], row['grant_amount']
        repeated[key] += 1
        purpose = row['grant_purpose']
        if year in ('2021', '2024'):
            purpose_source = 'return XML'
        elif year in ('2020', '2022', '2023') and repeated[key] == 1:
            purpose_source = 'lake'
        elif year in ('2020', '2022', '2023'):
            purpose, purpose_source = '', 'blank: repeat of recipient and amount, lake holds one'
        else:
            purpose, purpose_source = '', 'blank: not in the extraction'
        yield {
            'source': 'return XML' if year == '2021' else 'raw',
            'object_id': object_id,
            'tax_year': year,
            'row': str(i),
            'recipient_name': row['recipient_name'],
            'recipient_city': row['recipient_city'],
            'recipient_state': row['recipient_state'],
            'recipient_zip': row['recipient_zip'] if year == '2021' or not row['country'] else '',
            'grant_amount': row['grant_amount'],
            'grant_purpose': purpose,
            'purpose_source': purpose_source,
        }


def parse_return(path, meta):
    year, object_id = meta['tax_year'], meta['object_id']
    header, rows = parse(path)
    if (header['ein'], header['end']) != ('562618866', f'{year}-12-31'):
        raise ValueError(f'{year}: foundation EIN or tax period does not match')
    if not rows or any(not re.fullmatch(r'[0-9]+', row['grant_amount'])
                       or int(row['grant_amount']) <= 0 for row in rows):
        raise ValueError(f'{year}: missing rows or invalid grant amounts')
    total = sum(int(row['grant_amount']) for row in rows)
    line_matches = bool(header['total']) and int(header['total']) == total
    print(f"{year} | {len(rows):,} parsed grants | ${total:,} | filed total ${header['total'] or 'unavailable'} "
          f"| {'MATCH' if line_matches else 'DIFFERS'}")
    if not line_matches:
        raise ValueError(f'{year}: grant amounts do not add to the filed total')
    if (len(rows), total) != (int(meta['grants']), int(meta['total_usd'])):
        raise ValueError(f'{year}: count or dollars differ from data/returns.tsv')
    return rows, list(project(year, object_id, rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--fetch', action='store_true', help='download every listed IRS return')
    mode.add_argument('--xml', nargs=2, metavar=('YEAR', 'FILE'), action='append',
                      help='read one or more local XML copies')
    args = parser.parse_args()
    try:
        output_root = Path('out')
        output_root.mkdir(exist_ok=True)
        out = output_root / Path(mkdtemp(prefix='returns-', dir=output_root)).name
        print(f'Output: {out}')
        returns = {row['tax_year']: row for row in read_tsv(Path('data/returns.tsv'))}
        reference = read_tsv(Path('data/grants_paid_2017_2024.tsv'))
        if args.fetch:
            inputs = []
            for year, meta in returns.items():
                path = out / f"{meta['object_id']}_public.xml"
                with urlopen(meta['url'], timeout=90) as response, path.open('xb') as file:
                    shutil.copyfileobj(response, file)
                inputs.append((year, path))
        else:
            inputs = [(year, Path(path)) for year, path in args.xml]
            if len({year for year, _ in inputs}) != len(inputs):
                raise ValueError('select each tax year once')
        raw = []
        projected = []
        valid = True
        for year, path in sorted(inputs):
            parsed, rows = parse_return(path, returns[year])
            raw.extend(dict(row, tax_year=year, object_id=returns[year]['object_id'], row=i)
                       for i, row in enumerate(parsed, 1))
            projected.extend(rows)
            expected = [row for row in reference if row['tax_year'] == year]
            fields = {key: sum(a[key] != b[key] for a, b in zip(rows, expected)) for key in MASTER_FIELDS}
            equal = len(rows) == len(expected) and not any(fields.values())
            valid &= equal
            print(f"{'PASS' if equal else 'FAIL'} | {year} | rows compared in filing order | "
                  f"{'all columns match' if equal else {k: v for k, v in fields.items() if v}}")
        raw_fields = ('tax_year', 'object_id', 'row', *tuple(parsed[0]))
        write_tsv(out / 'parsed_grants.tsv', raw_fields, raw)
        write_tsv(out / 'comparable_grants.tsv', MASTER_FIELDS, projected)
        return 0 if valid else 1
    except (OSError, ValueError, KeyError) as exc:
        print(f'FAIL | {exc}')
        return 1


if __name__ == '__main__':
    sys.exit(main())
