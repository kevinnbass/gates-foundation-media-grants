"""Rebuild tables and copy values for the foundation's grants committed."""

from collections import Counter, defaultdict
from decimal import Decimal
import re

from committed_parse import UPDATE
from tables import (
    CLASSES, MEDIA, PLURAL_LABELS, grant_dollars, quantize, rounded_dollars, write_tsv,
)

GRANTEE = 'grantee'


def totals(master):
    counts = Counter()
    amounts = Counter()
    for row in master:
        name = row[GRANTEE]
        counts[name] += 1
        amounts[name] += int(row['amount_usd'])
    return {name: (count, amounts[name]) for name, count in counts.items()}


def join(master, classifications):
    if classifications.keys() != {row[GRANTEE] for row in master}:
        raise ValueError('classification must cover every exact grantee name once, including the blank name')
    for row in classifications.values():
        if any(row[key] not in CLASSES for key in ('class', 'class_1', 'class_2')):
            raise ValueError('unrecognised class in the grantee table')
        if row['class'] in MEDIA and not all(row[key] for key in (GRANTEE, 'brand', 'display_name', 'country')):
            raise ValueError('a counted grantee lacks a name, organisation, display name or country')
    output = []
    for row in master:
        name = row[GRANTEE]
        grantee = classifications[name]
        if grantee['class'] in MEDIA:
            output.append({
                'source': "foundation's list of grants committed",
                'source_id': row['grant_id'],
                'year': row['year'],
                'recipient_as_filed': name,
                'brand': grantee['brand'],
                'display_name': grantee['display_name'],
                'class': grantee['class'],
                'country': grantee['country'],
                'amount_usd': row['amount_usd'] + '.00',
                'purpose': '',
            })
    return output


def prepare(master, out):
    groups = defaultdict(list)
    for row in master:
        groups[row[GRANTEE]].append(row)
    by_grantee = totals(master)
    roster = []
    for name, grants in sorted(groups.items()):
        count, dollars = by_grantee[name]
        locations = {
            ', '.join(filter(None, (row['city'], row['state'], row['country'])))
            for row in grants
        }
        websites = {row['website'] for row in grants}
        topics = {topic.strip() for row in grants for topic in row['topic'].split('|')}
        first, last = min(row['year'] for row in grants), max(row['year'] for row in grants)
        roster.append({
            GRANTEE: name, 'n_grants': count, 'total_usd': dollars,
            'years': f'{first} to {last}',
            'locations': ' | '.join(sorted(locations - {''})),
            'websites': ' | '.join(sorted(websites - {''})),
            'topics': ' | '.join(sorted(topics - {''})),
        })
    path = out / 'names.tsv'
    write_tsv(path, (GRANTEE, 'n_grants', 'total_usd', 'years', 'locations', 'websites', 'topics'), roster)
    print(f'{len(roster):,} distinct listed names written to {path}')


def facts(master, media, orgs, classifications, source, paid_media, paid_years):
    update = UPDATE.fullmatch(source['updated_line'])
    if not update:
        raise ValueError('the source note must give the foundation list update date')
    all_usd = sum(int(row['amount_usd']) for row in master)
    media_usd = grant_dollars(media)
    last = max(row['year'] for row in master)
    start_paid, last_paid = paid_years
    left = [row for row in classifications.values()
            if row['class'] == 'not_media' and row['basis'].startswith('ruling: both readers media; left out')]
    if len(orgs) > 1 and orgs[0]['total_usd'] == orgs[1]['total_usd']:
        raise ValueError('two organisations tie for the largest')
    if not any(row['brand'] == 'BBC' for row in media):
        raise ValueError('the BBC and BBC Media Action note needs the BBC')
    rows = [
        ('list_updated', ' '.join(update.groups()), "first line of the foundation's file"),
        ('all_committed_bn', rounded_dollars(Decimal(all_usd), 9, 'billion', '0.1'), 'sum of every grant on the list'),
        ('all_grants_n', f'{len(master):,}', 'grants on the list'),
        ('grantees_n', f'{len(classifications):,}', 'distinct grantee names on the list'),
        ('agree_n', f"{sum(row['class_1'] == row['class_2'] for row in classifications.values()):,}",
         'grantee names both readers put in the same class (data/committed/grantee_classification.tsv)'),
        ('media_share_pct', str(quantize(100 * media_usd / all_usd, '0.01')), 'media-class dollars over all dollars on the list'),
        ('names_n', f"{len({row['recipient_as_filed'] for row in media}):,}",
         'grantee names as listed behind the media organisations'),
        ('list_first_year', min(row['year'] for row in master), 'earliest year of a grant on the list'),
        ('list_last_year', last, 'latest year of a grant on the list'),
        ('media_first_year', min(row['year'] for row in media), 'earliest year of a media-class grant'),
        ('left_out_n', f'{len(left):,}', "grantee names both readers called media that the author's rule leaves out "
         '(education providers, school software and game makers, book publishers and borderline cases)'),
        ('left_out_usd_m', rounded_dollars(Decimal(sum(int(row['total_usd']) for row in left)), 6, 'million'),
         'their grants of every kind'),
    ]
    named = (
        ('khan', 'Khan Academy'), ('teaching_channel', 'The Teaching Channel'),
        ('scholastic', 'Scholastic'), ('common_sense', 'Common Sense Media'),
    )
    for key, name in named:
        matches = [row for grantee, row in classifications.items() if grantee.startswith(name)]
        if not matches or any(row['class'] != 'not_media' for row in matches):
            raise ValueError(f'inconsistent class for {name}')
        amount = sum(int(row['total_usd']) for row in matches)
        rows.append((f'{key}_usd_m', rounded_dollars(Decimal(amount), 6, 'million', '0.1'),
                     'grants to: ' + ' | '.join(row[GRANTEE] for row in matches)))
    since = grant_dollars(row for row in media if row['year'] >= start_paid)
    window = grant_dollars(row for row in media if start_paid <= row['year'] <= last_paid)
    rows.extend((
        (f'since{start_paid}_usd_m', rounded_dollars(since, 6, 'million'),
         f'media-class dollars committed in {start_paid} or later'),
        (f'committed_{start_paid}_{last_paid}_usd_m', rounded_dollars(window, 6, 'million'),
         f'media-class dollars committed in {start_paid} to {last_paid}'),
        (f'paid_{start_paid}_{last_paid}_usd_m', rounded_dollars(grant_dollars(paid_media), 6, 'million'),
         f'media-class dollars paid on the tax returns of {start_paid} to {last_paid} (expected/media_grants.tsv)'),
        ('last_year_n', f"{sum(row['year'] == last for row in media):,}", f'media-class grants dated {last}'),
        ('largest_org', orgs[0]['organisation'], 'the organisation with the most media-class dollars in this table'),
    ))
    return [dict(zip(('id', 'value', 'source'), row)) for row in rows]


def summary(media, orgs, fact_rows):
    values = {row['id']: row['value'] for row in fact_rows}
    lines = [
        f"The Bill & Melinda Gates Foundation's own list shows ${int(grant_dollars(media)):,} "
        f"committed to {len(orgs):,} media organisations in {len(media):,} grants, "
        f"from {values['media_first_year']} to {values['list_updated']}.",
        '',
    ]
    for kind, label in zip(MEDIA, PLURAL_LABELS):
        rows = [row for row in media if row['class'] == kind]
        count = len({row['brand'] for row in rows})
        lines.append(f'- {label} received commitments of ${int(grant_dollars(rows)):,} '
                     f'in {len(rows):,} grants to {count:,} organisations.')
    largest = orgs[0]
    lines.extend((
        '',
        f"These grants were {values['media_share_pct']}% of the {values['all_committed_bn']} on the list. "
        f"The largest recipient was {largest['organisation']}, at ${int(largest['total_usd']):,}.",
    ))
    return '\n'.join(lines)
