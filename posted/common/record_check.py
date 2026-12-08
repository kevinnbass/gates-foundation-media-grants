"""Checks a figure's record.tsv against its facts.tsv and against the page the builder wrote.

record.tsv columns: id, kind (mark: a drawn shape; input: a value the builder reads), text (as printed), states (facts the text states: key|format, separated by ' ; '),
fixed (numbers that belong to fixed wording, each 'number = source', separated by ' ; '), source (where in this repository).
A row passes when (1) every fact it cites exists and its formatted value is in the text, and (2) every number left in the text
after the cited values are taken out is declared in fixed. The page passes when every record row of kind other than 'mark' or
'picture' has an element of the same id whose text equals the record's text, and the page has no element the record lacks."""
import csv
import re

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
ABBR = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
NUM = re.compile(r'\d[\d,.]*\d|\d')


def fmt(value, how):
    v = str(value)
    if how == 'usd':            # whole dollars; a split sum printed to the cent is rounded to the dollar
        return f'${int(round(float(v))):,}'
    if how == 'mil':            # three significant figures: $20.3M, $8.31M, $825K
        x = float(v)
        if x >= 1e6:
            return f'${x / 1e6:.1f}M' if x / 1e6 >= 10 else f'${x / 1e6:.2f}M'
        return f'${x / 1e3:.0f}K'
    if how == 'int':
        return f'{int(v):,}'
    if how == 'raw':
        return v
    if how == 'straight':       # the figure prints straight quotation marks where the table has curly ones
        return v.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    if how == 'cents':          # 88127255.00 -> 88,127,255.00
        return f'{float(v):,.2f}'
    if how == 'month':          # 1999-12 -> December 1999
        y, m = v.split('-')
        return f'{MONTHS[int(m) - 1]} {y}'
    if how == 'monthonly':      # 2026-11 -> November
        return MONTHS[int(v.split('-')[1]) - 1]
    if how == 'mon':            # 2010-12 -> Dec. 2010
        y, m = v.split('-')
        return f'{ABBR[int(m) - 1]} {y}'
    if how.startswith('pct'):   # pct1 -> 50.3%
        return f'{float(v):.{int(how[3:])}f}%'
    if how.startswith('dec'):   # dec1 -> 50.3
        return f'{float(v):.{int(how[3:])}f}'
    raise ValueError(f'unknown format {how}')


def read(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def check(record_path, facts_path, page_elements=None, drawn=None):
    """Returns a list of failures (empty when the record binds). drawn: id -> value of the builder's input/record_as_drawn.tsv;
    a record row of kind 'input' (id 'input:<id>') must then hold that value exactly as its text."""
    facts = {r['key']: r['value'] for r in read(facts_path)}
    rec = read(record_path)
    bad = []
    for r in rec:
        text = r['text']
        strings = []
        for item in filter(None, (x.strip() for x in r['states'].split(' ; '))):
            key, _, how = item.rpartition('|')
            if key not in facts:
                bad.append(f"{r['id']}: cites missing fact {key}")
                continue
            s = fmt(facts[key], how)
            if s not in text:
                bad.append(f"{r['id']}: fact {key} = {s} not in its text")
            strings.append(s)
        strings += [x.split(' = ')[0].strip() for x in filter(None, (y.strip() for y in r['fixed'].split(' ; ')))]
        rest = text
        for s in sorted(strings, key=len, reverse=True):   # the longest first, so that 9 is not taken out of 1999
            rest = rest.replace(s, ' ')
        left = NUM.findall(rest)
        if left:
            bad.append(f"{r['id']}: numbers neither cited nor declared fixed: {left}")
    for r in rec:
        if r['kind'] == 'input':
            k = r['id'].split(':', 1)[1]
            if drawn is None or k not in drawn:
                bad.append(f"{r['id']}: no such row in input/record_as_drawn.tsv")
            elif drawn[k] != r['text']:
                bad.append(f"{r['id']}: input value {drawn[k]!r} differs from the record {r['text']!r}")
    if page_elements is not None:
        page = dict(page_elements)
        ids = {r['id'] for r in rec}
        for r in rec:
            if r['kind'] in ('mark', 'picture', 'input'):
                continue
            if r['id'] not in page:
                bad.append(f"{r['id']}: not on the page")
            elif page[r['id']] != r['text']:
                bad.append(f"{r['id']}: page text differs: {page[r['id']][:80]!r} vs record {r['text'][:80]!r}")
        for k in page:
            if k not in ids:
                bad.append(f'{k}: on the page, not in the record')
    return bad
