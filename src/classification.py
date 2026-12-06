"""Prepare a roster for a separate reading and compare the resulting classes."""

from collections import defaultdict

from tables import CLASSES, MEDIA, keyed, payee_totals, read_tsv, write_tsv

KEY = 'recipient_as_filed'


def prepare(master, out):
    rows = defaultdict(list)
    for row in master:
        rows[row['recipient_name']].append(row)
    totals = payee_totals(master)
    roster = []
    for name in sorted(rows):
        grants = rows[name]
        count, dollars = totals[name]
        addresses = sorted({(row['recipient_city'], row['recipient_state']) for row in grants})
        purposes = dict.fromkeys(row['grant_purpose'] for row in grants if row['grant_purpose'])
        roster.append({
            KEY: name, 'n_grants': count, 'total_usd': dollars,
            'locations': ' | '.join(', '.join(filter(None, address)) for address in addresses if any(address)),
            'purpose_examples': ' | '.join(purpose[:160] for purpose in list(purposes)[:3]),
        })
    path = out / 'names.tsv'
    write_tsv(path, (KEY, 'n_grants', 'total_usd', 'locations', 'purpose_examples'), roster)
    print(f'{len(roster):,} distinct filed names written to {path}')


def compare(reference, candidate, out, key=KEY):
    actual = keyed(read_tsv(candidate), key)
    if set(actual) != set(reference):
        raise ValueError(f'coverage differs: {len(reference.keys() - actual.keys())} missing, '
                         f'{len(actual.keys() - reference.keys())} extra')
    if any(row['class'] not in CLASSES for row in actual.values()):
        raise ValueError('candidate contains an unrecognised class')
    crossings = defaultdict(lambda: [0, 0, 0])
    deltas = []
    for name, old in reference.items():
        new = actual[name]
        before, after = old['class'], new['class']
        if before == after:
            continue
        grants, dollars = int(old['n_grants']), int(old['total_usd'])
        total = crossings[before, after]
        total[0] += 1
        total[1] += grants
        total[2] += dollars
        deltas.append({key: name, 'published_class': before, 'candidate_class': after,
                       'grants': grants, 'total_usd': dollars})
    path = out / 'classification_differences.tsv'
    write_tsv(path, (key, 'published_class', 'candidate_class', 'grants', 'total_usd'), deltas)
    print(f'{len(reference):,} names covered; {len(deltas):,} class differences')
    for (before, after), (names, grants, dollars) in sorted(crossings.items()):
        print(f'{before} to {after}: {names:,} names, {grants:,} grants, ${dollars:,}')
    inclusion_changes = sum(totals[0] for (before, after), totals in crossings.items()
                            if (before in MEDIA) != (after in MEDIA))
    print(f'Differences in media inclusion: {inclusion_changes:,} names')
    for label in ('class_1', 'class_2'):
        print(f"Agreement with {label}: {sum(row['class'] == actual[name]['class'] for name, row in reference.items()):,} names")
    print(f'Differences written to {path}')
