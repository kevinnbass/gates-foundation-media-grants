"""Input validation, grant aggregation and numeric annotation."""

import csv
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from html import escape
import json
import re
from string import Formatter

CLASSES = ('news_outlet', 'journalism_org', 'media_content')
FIELDS = ('source', 'source_id', 'year', 'recipient_as_filed', 'brand',
          'display_name', 'class', 'country', 'amount_usd', 'purpose')
FACT_FIELDS = ('id', 'value', 'source')
NUMBER_FIELDS = ('id', 'value', 'raw', 'how_computed')
COPY_KEYS = ('mast_left', 'mast_right', 'kicker', 'headline', 'sub', 'class_labels',
             'notes', 'foot', 'built_utc', 'more_label')
OPTIONAL_COPY_KEYS = ('table_title', 'years_caption')
NUMERIC = re.compile(r'\d+(?:[.,]\d+)*|(?<=Part )[IVXLCDM]+\b')
MONEY_KEYS = ('total', 'total_news', 'total_journalism', 'total_content', 'largest_total')
MONEY_INPUT = re.compile(r'[+]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)')


def records(path, required):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t', strict=True)
        fields = reader.fieldnames or ()
        if set(required) - set(fields) or len(fields) != len(set(fields)):
            raise ValueError(f'{path}: expected TSV columns {", ".join(required)}')
        for index, row in enumerate(reader, 1):
            if None in row or None in row.values():
                raise ValueError(f'{path}: malformed data row {index}')
            yield row


def parse_cents(value):
    value = value.strip()
    if not MONEY_INPUT.fullmatch(value):
        raise ValueError(f'expected a non-negative dollar amount, got {value!r}')
    with localcontext() as ctx:
        ctx.prec = max(40, len(value) + 4)
        cents = Decimal(value) * 100
        if cents != cents.to_integral_value():
            raise ValueError(f'fractional cent in {value!r}')
        return int(cents)


def raw_dollars(cents):
    dollars, fraction = divmod(cents, 100)
    return f'{dollars}.{fraction:02d}'


def money(cents, style='compact'):
    if style == 'usd':
        dollars, fraction = divmod(cents, 100)
        return f'${dollars:,}.{fraction:02d}' if fraction else f'${dollars:,}'
    with localcontext() as ctx:
        ctx.prec = max(40, len(str(cents)) + 4)
        millions = Decimal(cents) / 100_000_000
        if style == 'compact':
            thousands = (millions * 1000).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
            if thousands < 1000:
                return f'${thousands:,}K'
            hundredths = millions.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            if hundredths < 10:
                return f'${hundredths:,.2f}M'
            tenths = millions.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
            return f'${tenths:,.1f}M'
        if style in {'m0', 'm1', 'm2'}:
            places = int(style[1])
            amount = millions.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
            return f'${amount:,.{places}f} million'
    raise ValueError(f'unknown money format {style!r}')


@dataclass(frozen=True)
class Grant:
    index: int
    brand: str
    name: str
    kind: str
    country: str
    year: int
    cents: int
    purpose: str


@dataclass(frozen=True)
class Brand:
    key: str
    kind: str
    rows: tuple
    largest: Grant
    cents: int

    @property
    def name(self):
        return self.largest.name

    @property
    def countries(self):
        countries = {row.country for row in self.rows}
        return ', '.join(sorted(countries - {''}, key=lambda country: (country.casefold(), country)) +
                         (['Country unlisted'] if '' in countries else []))

    @property
    def years(self):
        return min(row.year for row in self.rows), max(row.year for row in self.rows)


def read_grants(path):
    rows = []
    for i, row in enumerate(records(path, FIELDS), 1):
        brand, name = row['brand'].strip(), row['display_name'].strip()
        kind, year = row['class'], row['year'].strip()
        if not brand or not name or kind not in CLASSES or not re.fullmatch(r'[0-9]{4}', year):
            raise ValueError(f'{path}: invalid brand, display_name, class or year in data row {i}')
        try:
            cents = parse_cents(row['amount_usd'])
        except ValueError as exc:
            raise ValueError(f'{path}: data row {i}: {exc}') from exc
        rows.append(Grant(i, brand, name, kind, row['country'].strip(), int(year), cents, row['purpose']))
    if not rows:
        raise ValueError(f'{path}: no grants')
    return rows


def aggregate(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(row.brand, []).append(row)
    brands = []
    for key, group in grouped.items():
        kind = group[0].kind
        if any(row.kind != kind for row in group):
            raise ValueError(f'brand {key!r} appears in more than one class')
        largest = max(group, key=lambda row: (row.cents, -row.index))
        brands.append(Brand(key, kind, tuple(group), largest, sum(row.cents for row in group)))
    return sorted(brands, key=lambda b: (-b.cents, b.key.casefold(), b.key))


def read_copy(path):
    copy = json.loads(path.read_text(encoding='utf-8'))
    if (not isinstance(copy, dict) or set(COPY_KEYS) - copy.keys()
            or copy.keys() - set(COPY_KEYS + OPTIONAL_COPY_KEYS)):
        raise ValueError(f'{path}: expected copy keys {", ".join(COPY_KEYS)}; '
                         f'optional keys {", ".join(OPTIONAL_COPY_KEYS)}')
    for key in copy.keys() - {'class_labels', 'notes'}:
        if not isinstance(copy[key], str):
            raise ValueError(f'{path}: {key} must be a string')
    labels = copy['class_labels']
    if not isinstance(labels, dict) or set(labels) != set(CLASSES) or any(
            not isinstance(label, str) or not label.strip() for label in labels.values()):
        raise ValueError(f'{path}: class_labels must name each of {", ".join(CLASSES)}')
    if not isinstance(copy['notes'], list) or len(copy['notes']) > 4 or any(
            not isinstance(note, str) for note in copy['notes']):
        raise ValueError(f'{path}: notes must be a list of up to four strings')
    if not copy['built_utc'].strip() or any(char in copy['built_utc'] for char in '\r\n\t'):
        raise ValueError(f'{path}: built_utc must be nonempty and on one line')
    return copy


def read_external(path):
    facts = {}
    if path:
        for row in records(path, FACT_FIELDS):
            key = row['id']
            if (not re.fullmatch(r'[\w.-]+', key) or key in facts or not row['value'].strip()
                    or not row['source'].strip() or any(c in row['value'] for c in '\r\n\t')):
                raise ValueError(f'{path}: invalid or repeated fact {key!r}')
            facts[key] = (row['value'], row['source'])
    return facts


def metrics(rows, brands):
    by_class = {kind: [b for b in brands if b.kind == kind] for kind in CLASSES}
    years = {r.year for r in rows}
    values = {
        'total': (sum(row.cents for row in rows), 'sum amount_usd of all grant rows'),
        'n_orgs': (len(brands), 'count distinct brand'),
        'n_grants': (len(rows), 'count grant rows'),
        'first_year': (min(years), 'minimum year'),
        'last_year': (max(years), 'maximum year'),
        'n_years': (len(years), 'count distinct year'),
        'n_countries': (len({r.country for r in rows if r.country}), 'count distinct nonblank country'),
        'largest_total': (brands[0].cents, 'sum amount_usd for the largest brand'),
    }
    for kind, suffix in zip(CLASSES, ('news', 'journalism', 'content')):
        values[f'total_{suffix}'] = (sum(b.cents for b in by_class[kind]), f'sum amount_usd for {kind}')
        values[f'n_{suffix}'] = (len(by_class[kind]), f'count distinct brand for {kind}')
    return values


@dataclass(frozen=True)
class Run:
    text: str
    fact: str = ''
    bold: bool = False
    member: str = ''


class Facts:
    def __init__(self):
        self.values = {}

    def number(self, key, shown, raw, how, bold=False):
        entry = (str(shown), str(raw), how)
        if self.values.setdefault(key, entry) != entry:
            raise ValueError(f'inconsistent value for fact {key}')
        return Run(str(shown), key, bold)

    def amount(self, key, cents, how, style='compact', bold=False):
        return self.number(key, money(cents, style), raw_dollars(cents), how, bold)

    def annotate(self, element, text, how, bold=False):
        runs = []
        cursor = 0
        for match in NUMERIC.finditer(text):
            if match.start() > cursor:
                runs.append(Run(text[cursor:match.start()], bold=bold))
            key = f'literal.{element}.{match.start()}'
            value = match.group()
            raw = '15' if value == 'XV' else value
            runs.append(self.number(key, value, raw, how, bold))
            cursor = match.end()
        if cursor < len(text):
            runs.append(Run(text[cursor:], bold=bold))
        return runs


def template_runs(facts, element, template, values, largest_name, built, external, more=None):
    runs = []
    bold = False
    # The footer's double asterisks delimit bold fragments, including placeholders.
    segments = template.split('**') if element == 'foot' else [template]
    for segment_index, segment in enumerate(segments):
        for part_index, (literal, field, spec, conversion) in enumerate(Formatter().parse(segment)):
            literal_key = f'{element}.{segment_index}.{part_index}'
            runs.extend(facts.annotate(literal_key, literal, f'literal text in copy.json {element}', bold))
            if field is None:
                continue
            if conversion:
                raise ValueError(f'{element}: template conversions are not supported')
            if field == 'fact' and spec in external:
                value, source = external[spec]
                runs.append(facts.number(f'external.{spec}', value, value, source, bold))
            elif field in MONEY_KEYS:
                amount, how = values[field]
                runs.append(facts.amount(f'{field}.{spec or "compact"}', amount, how, spec or 'compact', bold))
            elif field in values and not spec:
                value, how = values[field]
                runs.append(facts.number(field, value, value, how, bold))
            elif field == 'largest_name' and not spec:
                runs.extend(facts.annotate(literal_key + '.largest_name', largest_name,
                                           'display_name of the largest grant to the largest brand', bold))
            elif field == 'built' and not spec:
                runs.append(facts.number('built', built, built, 'copy.json built_utc', bold))
            elif more and field == 'n' and not spec:
                count, _, kind = more
                runs.append(facts.number(element + '.n', count, count, f'count grouped brands in {kind}', bold))
            elif more and field == 'usd':
                _, cents, kind = more
                runs.append(facts.amount(element + '.' + (spec or 'compact'), cents,
                                         f'sum amount_usd for grouped brands in {kind}',
                                         spec or 'compact', bold))
            else:
                raise ValueError(f'{element}: unknown placeholder {{{field}{":" + spec if spec else ""}}}')
        bold = not bold
    if len(segments) % 2 == 0:
        raise ValueError('foot: unmatched bold marker')
    return runs


def purpose_prefix(text):
    if len(text) <= 150:
        return text, False
    if text[150].isspace():
        return text[:150].rstrip(), True
    return re.sub(r'\S+\Z', '', text[:150]).rstrip(), True


def markup(run, svg=False):
    string = escape(run.text, quote=False).replace('\r', '&#13;')
    if not (run.fact or run.bold or run.member):
        return string
    tag = 'tspan' if svg else 'span'
    fact = f' data-fact="{escape(run.fact)}"' if run.fact else ''
    weight = ' class="strong"' if run.bold else ''
    member = f' data-member="{escape(run.member)}"' if run.member else ''
    return f'<{tag}{fact}{weight}{member}>{string}</{tag}>'
