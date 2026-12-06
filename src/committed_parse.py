"""Compare a saved foundation grant CSV with the published grants table."""

import argparse
import csv
from decimal import Decimal, DecimalException
from pathlib import Path
import re
import sys
from tempfile import mkdtemp

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tables import write_tsv

GRANTS = 'grants_committed.tsv'
OUTPUT_FIELDS = (
    'grant_id', 'grantee', 'division', 'date', 'year', 'months', 'amount_usd',
    'website', 'city', 'state', 'country', 'region_served', 'topic',
)
CSV_FIELDS = {
    'grant_id': 'GRANT ID', 'grantee': 'GRANTEE', 'division': 'DIVISION',
    'date': 'DATE COMMITTED', 'months': 'DURATION (MONTHS)',
    'amount_usd': 'AMOUNT COMMITTED', 'website': 'GRANTEE WEBSITE',
    'city': 'GRANTEE CITY', 'state': 'GRANTEE STATE', 'country': 'GRANTEE COUNTRY',
    'region_served': 'REGION SERVED', 'topic': 'TOPIC',
}
UPDATE = re.compile(r'"?Updated (\d{1,2}) ([A-Z][a-z]+), (\d{4})"?')
EMAIL = re.compile(
    r"(?<![\w.!#$%&'*+/=?^`{|}~-])[\w.!#$%&'*+/=?^`{|}~-]{1,64}"
    r"@[\w.-]{1,253}\.[A-Za-z]{2,63}\b", re.ASCII
)


def parse(path):
    with path.open(encoding='utf-8-sig') as stream:
        update = stream.readline().strip()
        if not UPDATE.fullmatch(update):
            raise ValueError('the first line must give the foundation list update date')
        reader = csv.DictReader(stream)
        if not set(CSV_FIELDS.values()) <= set(reader.fieldnames or ()):
            raise ValueError('missing grant fields in CSV header')
        rows = []
        for row in reader:
            if any(row[field] is None for field in CSV_FIELDS.values()):
                raise ValueError(f'missing grant field at CSV line {reader.line_num + 1}')
            fields = {key: row[column].strip() for key, column in CSV_FIELDS.items()}
            if not re.fullmatch(r'\d{4}-\d{2}', fields['date']):
                raise ValueError(f'invalid grant date at CSV line {reader.line_num + 1}')
            fields['year'] = fields['date'][:4]
            amount = fields['amount_usd'].replace(',', '').replace('$', '').strip()
            fields['amount_usd'] = str(int(Decimal(amount).to_integral_value()))
            rows.append(fields)
    if not rows:
        raise ValueError('no grant rows in CSV')
    return update, rows


def publication_rows(rows):
    """Omit website cells that contain an email address."""
    for row in rows:
        yield dict(row, website='') if EMAIL.search(row['website']) else row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path, metavar='SAVED_CSV')
    args = parser.parse_args()
    try:
        update, rows = parse(args.csv)
        parent = Path('out')
        parent.mkdir(exist_ok=True)
        target = parent / Path(mkdtemp(prefix='run-', dir=parent)).name / GRANTS
        write_tsv(target, OUTPUT_FIELDS, publication_rows(rows))
        print(update)
        print(f'{len(rows):,} grants written to {target}')
        published = Path('data/committed') / GRANTS
        matched = target.read_bytes() == published.read_bytes()
        print(f"{'PASS' if matched else 'FAIL'} | {GRANTS} matches the published snapshot")
        return 0 if matched else 1
    except (OSError, ValueError, OverflowError, DecimalException, csv.Error) as exc:
        print(f'FAIL | {exc}')
        return 1


if __name__ == '__main__':
    sys.exit(main())
