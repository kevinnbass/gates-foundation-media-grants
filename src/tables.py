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


MATCHING_GIFT = 'EMPLOYEE MATCHING GIFT'
AWARENESS = 'PUBLIC AWARENESS AND ANALYSIS'


def is_matching_gift(purpose):
    return MATCHING_GIFT in purpose.upper()


def exclude_matching_gifts(media, itemised_years):
    kept, excluded = [], []
    for row in media:
        if is_matching_gift(row['purpose']):
            if row['year'] not in itemised_years:
                raise ValueError('a media-class matching gift falls outside the itemised years')
            excluded.append(row)
        else:
            kept.append(row)
    return kept, excluded


def awareness_share(rows):
    awareness = grant_dollars(row for row in rows if AWARENESS in row['purpose'].upper())
    return str(quantize(100 * awareness / grant_dollars(rows), '1'))


def facts(master, media, orgs, classifications, lookup, commitments, data, unknown, matching=None):
    paid = grant_dollars(media)
    all_paid = sum(int(row['grant_amount']) for row in master)
    years = sorted({int(row['tax_year']) for row in master})
    first, last = years[0], years[-1]
    if years != list(range(first, last + 1)):
        raise ValueError('the paid table must cover consecutive years')
    totals = payee_totals(master)
    unidentified = {name for name, row in lookup.items()
                    if row['identified'] != 'yes' and classifications[name]['class'] == 'not_media'}
    unknown = {name for name in unknown if classifications[name]['class'] == 'not_media'}
    unknown_dollars = sum(totals[name][1] for name in unknown)
    unidentified_dollars = sum(totals[name][1] for name in unidentified)
    if any(not row['purpose'].strip() for row in media):
        raise ValueError('a media grant lacks its filed program area')
    committed = grant_dollars(row for row in commitments if first <= int(row['year']) <= last)
    if len(orgs) > 1 and orgs[0]['total_usd'] == orgs[1]['total_usd']:
        raise ValueError('two organisations tie for the largest')
    if not any(row['brand'] == 'BBC' for row in media):
        raise ValueError('the BBC and BBC Media Action note needs the BBC')
    period = f'{first}-{last}'
    program_years = f'{period};' if matching is None else 'all years of the table;'
    rows = [
        ('lookup_n', f'{len(lookup):,}', 'recipient names sent to the lookup (at least one reader could not identify them)'),
        ('lookup_identified_n', f"{sum(row['identified'] == 'yes' for row in lookup.values()):,}",
         "of those, identified against the foundation's own grant list or the organisation's site"),
        ('unidentified_n', f'{len(unidentified):,}', 'lookup rows not identified and finally not media'),
        ('unidentified_usd_m', rounded_dollars(Decimal(unidentified_dollars), 6, 'million', '0.1'),
         f'their grants, {period}'),
        ('unidentified_usd', f'${unidentified_dollars:,}', 'the same, exact dollars'),
        ('pa_share_pct', awareness_share(media),
         f'media-grant dollars whose filed program-area text holds {AWARENESS}, over media-grant dollars '
         f'with any text on file ({program_years} every grant has text on the returns)'),
        ('pa_base_usd_m', rounded_dollars(paid, 6, 'million'), 'media-grant dollars with program-area text on file'),
        ('all_grants_bn', rounded_dollars(Decimal(all_paid), 9, 'billion', '0.1'),
         f'sum of every grant in the master table, {period}'),
        ('all_grants_n', f'{len(master):,}', 'rows of the master table'),
        ('recipients_n', f'{len(classifications):,}', 'distinct recipient names as filed'),
        ('agree_n', f"{sum(row['class_1'] == row['class_2'] for row in classifications.values()):,}",
         f'names both readers put in the same class ({data / "payee_classification.tsv"})'),
        ('media_share_pct', str(quantize(100 * paid / all_paid, '0.01')), 'media-class dollars over all grant dollars'),
        ('unknown_n', f'{len(unknown):,}', 'recipients finally not media that at least one reader could not identify'),
        ('unknown_usd_m', rounded_dollars(Decimal(unknown_dollars), 6, 'million'), f'their grants, {period}'),
        ('names_n', f"{len({row['recipient_as_filed'] for row in media}):,}",
         'recipient names as filed behind the media organisations'),
    ]
    commitment_id = 'committed_2017_2024_usd_m'
    commitment_file = 'data/committed_list_media_grants_2017_2024.tsv'
    if matching is not None:
        commitment_id = 'committed_same_years_usd_m'
        commitment_file = 'expected/committed/media_grants.tsv'
    rows.extend((
        (commitment_id, rounded_dollars(committed, 6, 'million'),
         f"media-class dollars committed in {first} to {last} on the foundation's own list ({commitment_file})"),
        ('paid_usd_m', rounded_dollars(paid, 6, 'million'), 'media-class dollars paid, this table'),
    ))
    if matching is not None:
        rows.extend(matching_facts(master, media, matching, totals, unidentified, years, data))
    rows.append(('largest_org', orgs[0]['organisation'],
                 'the organisation with the most media-class dollars in this table'))
    return [dict(zip(('id', 'value', 'source'), row)) for row in rows]


def matching_facts(master, media, matching, totals, unidentified, years, data):
    other = {row['recipient_name'] for row in master if row['recipient_name'] in unidentified
             and not is_matching_gift(row['grant_purpose'])}
    if len(other) != 1:
        raise ValueError('the note needs one unidentified payee with a grant other than a matching gift')
    other_name, = other
    first, second = map(str, years[:2])
    matching_brands = {row['brand'] for row in matching}
    missing_brands = matching_brands - {row['brand'] for row in media}
    all_matching = sum(row['tax_year'] in {first, second} and is_matching_gift(row['grant_purpose'])
                       for row in master)
    return [
        ('unidentified_max_usd', f'${max(totals[name][1] for name in unidentified):,}', 'the largest of the unidentified payees'),
        ('unidentified_under_50k_n', f'{sum(totals[name][1] < 50000 for name in unidentified):,}',
         'unidentified payees whose grants total under $50,000'),
        ('matching_rows_n', f'{len(matching):,}',
         f'employee matching gifts to media-class payees on the {first} and {second} returns, not counted '
         f'({data / "employee_matching_gifts_not_counted.tsv"})'),
        ('matching_usd', f'${int(grant_dollars(matching)):,}', 'their dollars'),
        ('matching_orgs_n', f'{len(matching_brands):,}', 'media organisations with such a row'),
        ('matching_orgs_off_n', f'{len(missing_brands):,}', 'of those, organisations with no other row (not on the figure)'),
        ('matching_all_rows_n', f'{all_matching:,}', f'all employee matching gift rows on the {first} and {second} returns, to any payee'),
        ('unidentified_other_usd', f'${totals[other_name][1]:,}',
         'the one unidentified payee whose grants are not employee matching gifts'),
        ('unidentified_matching_n', f'{len(unidentified - other):,}',
         'unidentified payees all of whose grants are employee matching gifts (not counted either way)'),
    ]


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
    commitment = values.get('committed_same_years_usd_m', values.get('committed_2017_2024_usd_m'))
    lines.extend((
        '',
        f"These grants were {values['media_share_pct']}% of the {values['all_grants_bn']} recorded on the returns. "
        f"The largest recipient was {largest['organisation']}, at ${int(largest['total_usd']):,}.",
        f"The foundation's own list reports {commitment} committed "
        f"to media organisations over the same years.",
    ))
    return '\n'.join(lines)
