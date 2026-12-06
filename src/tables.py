"""Join the publication inputs and compute the figure's supporting tables."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP

from grants import CLASSES as MEDIA

CLASSES = (*MEDIA, 'not_media')
MEDIA_FIELDS = ('source', 'source_id', 'year', 'recipient_as_filed', 'brand',
                'display_name', 'class', 'country', 'amount_usd', 'purpose')
ORG_FIELDS = ('rank', 'organisation', 'category', 'country', 'grants', 'total_usd',
              'first_year', 'last_year', 'by_year', 'names_as_filed')
LABELS = dict(zip(MEDIA, ('News outlet', 'Journalism organisation', 'Other media producer')))
PLURAL_LABELS = ('News outlets', 'Journalism organisations', 'Other media producers')


def read_tsv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def write_tsv(path, fields, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fields, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def keyed(rows, field):
    index = {row[field]: row for row in rows}
    if len(index) != len(rows):
        raise ValueError(f'duplicate {field}')
    return index


def payee_totals(master):
    counts = Counter(row['recipient_name'] for row in master)
    amounts = Counter()
    for row in master:
        amounts[row['recipient_name']] += int(row['grant_amount'])
    return {name: (count, amounts[name]) for name, count in counts.items()}


def return_totals(master):
    counts = Counter((row['tax_year'], row['object_id']) for row in master)
    amounts = Counter()
    for row in master:
        amounts[row['tax_year'], row['object_id']] += int(row['grant_amount'])
    return {key: (count, amounts[key]) for key, count in counts.items()}


def join(master, classifications):
    if set(classifications) != {row['recipient_name'] for row in master}:
        raise ValueError('classification must cover every distinct payee exactly once')
    for row in classifications.values():
        if any(row[key] not in CLASSES for key in ('class', 'class_1', 'class_2')):
            raise ValueError('unrecognised class in the payee table')
        if row['class'] in MEDIA and not all(row[key] for key in ('brand', 'display_name', 'country')):
            raise ValueError('a counted payee lacks an organisation, display name or country')
    output = []
    for row in master:
        name = row['recipient_name']
        payee = classifications[name]
        if payee['class'] in MEDIA:
            output.append({
                'source': '990-PF ' + row['source'],
                'source_id': f"{row['object_id']}:{row['row']}",
                'year': row['tax_year'],
                'recipient_as_filed': name,
                'brand': payee['brand'],
                'display_name': payee['display_name'],
                'class': payee['class'],
                'country': payee['country'],
                'amount_usd': row['grant_amount'] + '.00',
                'purpose': row['grant_purpose'],
            })
    return output


def grant_dollars(rows):
    return sum((Decimal(row['amount_usd']) for row in rows), Decimal(0))


def quantize(value, exponent):
    return value.quantize(Decimal(exponent), rounding=ROUND_HALF_UP)


def rounded_dollars(amount, power, unit, exponent='1'):
    return f'${quantize(amount / Decimal(10 ** power), exponent)} {unit}'


def organisations(grants):
    groups = defaultdict(list)
    for row in grants:
        groups[row['brand']].append(row)
    output = []
    for name, rows in groups.items():
        years = sorted({row['year'] for row in rows})
        output.append({
            'organisation': name, 'category': LABELS[rows[0]['class']], 'country': rows[0]['country'],
            'grants': len(rows), 'total_usd': int(grant_dollars(rows)),
            'first_year': years[0], 'last_year': years[-1],
            'by_year': '; '.join(f"{year} ${int(grant_dollars(r for r in rows if r['year'] == year)):,}"
                                 for year in years),
            'names_as_filed': ' | '.join(sorted({row['recipient_as_filed'] for row in rows})),
        })
    output.sort(key=lambda row: -row['total_usd'])
    for i, row in enumerate(output, 1):
        row['rank'] = i
    return output


def left_out(classifications):
    rows = (row for row in classifications
            if row['class'] == 'not_media' and (row['class_1'] in MEDIA or row['class_2'] in MEDIA))
    prefix = 'ruling: '
    output = []
    for row in sorted(rows, key=lambda row: -int(row['total_usd'])):
        if not row['basis'].startswith(prefix):
            raise ValueError('payee left out without a ruling')
        output.append({
            'name_as_listed': row['recipient_as_filed'],
            'grants': row['n_grants'],
            'total_usd': row['total_usd'],
            'reader_1': row['class_1'],
            'reader_2': row['class_2'],
            'reason_left_out': row['basis'][len(prefix):],
        })
    return output


def facts(master, media, orgs, classifications, lookup, commitments):
    paid = grant_dollars(media)
    all_paid = sum(int(row['grant_amount']) for row in master)
    totals = payee_totals(master)
    unidentified = [name for name, row in lookup.items()
                    if row['identified'] != 'yes' and classifications[name]['class'] == 'not_media']
    with_program = [row for row in media if row['purpose'].strip()]
    awareness = grant_dollars(row for row in with_program if 'PUBLIC AWARENESS AND ANALYSIS' in row['purpose'].upper())
    committed = sum((int(Decimal(row['amount_usd'])) for row in commitments if 2017 <= int(row['year']) <= 2024))
    if len(orgs) > 1 and orgs[0]['total_usd'] == orgs[1]['total_usd']:
        raise ValueError('two organisations tie for the largest')
    if not any(row['brand'] == 'BBC' for row in media):
        raise ValueError('the BBC and BBC Media Action note needs the BBC')
    rows = [
        ('unidentified_usd', f'${sum(totals[name][1] for name in unidentified):,}', 'the same, exact dollars'),
        ('pa_share_pct', str(quantize(100 * awareness / grant_dollars(with_program), '1')),
         'media-grant dollars whose filed program-area text holds PUBLIC AWARENESS AND ANALYSIS, over media-grant dollars with any text on file (2020-2024)'),
        ('all_grants_bn', rounded_dollars(Decimal(all_paid), 9, 'billion', '0.1'),
         'sum of every grant in the master table, 2017-2024'),
        ('recipients_n', f'{len(classifications):,}', 'distinct recipient names as filed'),
        ('agree_n', f"{sum(row['class_1'] == row['class_2'] for row in classifications.values()):,}",
         'names both readers put in the same class (data/payee_classification.tsv)'),
        ('media_share_pct', str(quantize(100 * paid / all_paid, '0.01')), 'media-class dollars over all grant dollars'),
        ('names_n', f"{len({row['recipient_as_filed'] for row in media}):,}",
         'recipient names as filed behind the media organisations'),
        ('committed_2017_2024_usd_m', rounded_dollars(Decimal(committed), 6, 'million'),
         "media-class dollars committed in 2017 to 2024 on the foundation's own list (data/committed_list_media_grants_2017_2024.tsv)"),
        ('paid_usd_m', rounded_dollars(paid, 6, 'million'), 'media-class dollars paid, this table'),
        ('largest_org', orgs[0]['organisation'], 'the organisation with the most media-class dollars in this table'),
    ]
    return [dict(zip(('id', 'value', 'source'), row)) for row in rows]


def summary(media, orgs, fact_rows):
    values = {row['id']: row['value'] for row in fact_rows}
    first, last = min(row['year'] for row in media), max(row['year'] for row in media)
    lines = [
        f"The Bill & Melinda Gates Foundation reported paying ${int(grant_dollars(media)):,} "
        f"to {len(orgs):,} media organisations in {len(media):,} grants in tax years {first} to {last}.",
        '',
    ]
    for kind, label in zip(MEDIA, PLURAL_LABELS):
        rows = [row for row in media if row['class'] == kind]
        n_orgs = len({row['brand'] for row in rows})
        lines.append(f'- {label} received ${int(grant_dollars(rows)):,} in {len(rows):,} grants to {n_orgs:,} organisations.')
    largest = orgs[0]
    lines.extend((
        '',
        f"These grants were {values['media_share_pct']}% of the {values['all_grants_bn']} recorded on the returns. "
        f"The largest recipient was {largest['organisation']}, at ${int(largest['total_usd']):,}.",
        f"The foundation's own list reports {values['committed_2017_2024_usd_m']} committed "
        f"to media organisations over the same years.",
    ))
    return '\n'.join(lines)
