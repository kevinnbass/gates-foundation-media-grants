"""Check rendered source, numeric ledgers and static layout against the input grants."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from string import Formatter
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

from build import (
    AMOUNT_GAP, AMOUNT_MIN_W, COLOURS, INLINE_GAP, META, NAME, PAGE_WIDTH,
    RIGHT_INSET, RIGHT_TEXT_X, ROW_PITCH, YEAR_BAR_H,
)
from grants import CLASSES, MONEY_KEYS, NUMERIC, Run, money, parse_cents, raw_dollars, read_copy, read_external
from typography import Style, Typesetter, font_faces

EPS = 0.000001
BANNED = re.compile(r'\b(?:motive|influence|bought|paid\s+for\s+coverage|propaganda|controls|puppet|bribe)\b', re.I)
OVERFULL_THOUSANDS = re.compile(r'\$\s*(?:\d{1,3}(?:,\d{3})+|\d{4,})(?:\.\d+)?K\b', re.I)
EMPTY_QUOTATION = re.compile(r'“\s*”|‘\s*’|"\s*"|(?<!\w)\'\s*\'(?!\w)')
UNRESOLVED = re.compile(r'\{[\w.]+(?::[^{}]+)?\}')
FILES = ('gates-media-flow.html', 'jobs.json', 'numbers.tsv', 'text.tsv', 'geometry.tsv')


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b):
    return abs(a - b) <= EPS


def all_close(left, right):
    return len(left) == len(right) and all(close(a, b) for a, b in zip(left, right))


def tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


@dataclass(frozen=True)
class Measured:
    element: str
    kind: str
    box: str
    x: float
    y: float
    width: float
    height: float
    min_height: float

    @property
    def group(self):
        return self.element.rsplit(':', 1)[0] if self.kind == 'text' else self.element


def read_geometry(path):
    return [Measured(row['element'], row['kind'], row['box'],
                     *(float(row[key]) for key in ('x', 'y', 'width', 'height', 'min_height')))
            for row in tsv(path)]


def css_map(style):
    return dict(part.split(':', 1) for part in style.split(';') if ':' in part)


def pixel(style, name):
    value = style.get(name, '0px')
    demand(value.endswith('px'), f'{name} lacks an explicit CSS pixel unit')
    return float(value[:-2])


class PageParser(HTMLParser):
    """Measure positions from actual HTML/SVG and recover each line and fact occurrence."""

    def __init__(self, source, typesetter):
        super().__init__(convert_charrefs=True)
        self.typesetter = typesetter
        self.in_body = False
        self.stack = []
        self.line = None
        self.line_parts = []
        self.line_visible = []
        self.fact = None
        self.fact_parts = []
        self.boxes = {}
        self.elements = {}
        self.nodes = {}
        self.segments = {}
        self.paths = {}
        self.ranked = []
        self.tables = []
        self.svg = []
        self.facts = []
        self.untracked = []
        self.text = defaultdict(str)
        self.members = defaultdict(dict)
        self.feed(source)
        self.close()
        demand(not self.in_body and not self.stack, 'unclosed body markup')

    def handle_starttag(self, tag, attrs):
        if tag == 'body':
            self.in_body = True
            return
        if not self.in_body:
            return
        a = dict(attrs)
        own = css_map(a.get('style', ''))
        x, y, box, inherited, bold, hidden = self.stack[-1][2:] if self.stack else (
            0, 0, None, {}, False, False)
        x += pixel(own, 'left')
        y += pixel(own, 'top')
        inherited = inherited | {key: own[key] for key in (
            'font-size', 'font-family', 'font-weight', 'line-height', 'text-transform') if key in own}
        classes = a.get('class', '').split()
        bold = bold or 'strong' in classes
        hidden = hidden or 'break' in classes
        if 'data-box' in a:
            box = a['data-box']
            demand(box not in self.boxes, f'duplicate box {box}')
            self.boxes[box] = (x, y, pixel(own, 'width'), pixel(own, 'height'))
        self.stack.append((tag, a, x, y, box, inherited, bold, hidden))

        if tag == 'svg':
            self.svg.append((box, a))
        if tag == 'rect' and box == 'years':
            demand('data-segment' in a, 'year bar rectangle has no segment binding')
        if tag == 'table':
            self.tables.append(box)
        if 'data-node' in a:
            node = a['data-node']
            demand(node not in self.nodes, f'duplicate node {node}')
            self.nodes[node] = a
            self.elements[node] = Measured(node, 'node', box, x + float(a['x']), y + float(a['y']),
                                          float(a['width']), float(a['height']), 0)
        if 'data-segment' in a:
            segment = a['data-segment']
            demand(tag == 'rect' and segment not in self.segments, f'duplicate or invalid bar segment {segment}')
            self.segments[segment] = a
            self.elements[segment] = Measured(segment, 'bar', box, x + float(a['x']), y + float(a['y']),
                                             float(a['width']), float(a['height']), 0)
        if 'data-from' in a:
            pair = a['data-from'], a['data-to']
            demand(pair not in self.paths, f'duplicate ribbon {pair}')
            self.paths[pair] = a
        if 'data-ranked' in a:
            self.ranked.append((a['data-ranked'], int(a['data-purpose-row'])))
        if 'data-element' in a:
            name = a['data-element']
            demand(self.line is None and name not in self.elements, f'duplicate or nested line {name}')
            size = pixel(inherited, 'font-size')
            leading = pixel(inherited, 'line-height')
            style = Style(size, leading, int(inherited['font-weight']),
                          inherited['font-family'].split(',')[0].strip("'"),
                          inherited.get('text-transform') == 'uppercase')
            if tag == 'text':
                x += float(a['x'])
                y += float(a['y']) - leading * 0.5 - size * 0.3
            demand(tag in ('span', 'text'), f'unexpected line tag {tag}')
            self.line = (name, a['data-group'], box, x, y, style, a.get('text-anchor', 'start'))
        if 'data-fact' in a:
            demand(self.fact is None and self.line is not None and tag in ('span', 'tspan') and not hidden,
                   'fact outside a visible line, nested or in the wrong tag')
            self.fact = a['data-fact']

    def handle_endtag(self, tag):
        if not self.in_body:
            return
        if tag == 'body':
            demand(not self.stack, 'unclosed tags inside body')
            self.in_body = False
            return
        opening, attrs, _, _, _, _, _, _ = self.stack.pop()
        demand(opening == tag, f'{tag} closes {opening}')
        if 'data-fact' in attrs:
            self.facts.append((self.fact, ''.join(self.fact_parts)))
            self.fact, self.fact_parts = None, []
        if 'data-element' in attrs:
            name, group, box, x, y, style, anchor = self.line
            value = ''.join(self.line_parts)
            width = sum(self.typesetter.width(part, style) for part in self.line_visible)
            width += 2 if self.line_visible else 0
            x -= width * {'start': 0, 'middle': .5, 'end': 1}[anchor]
            self.text[group] += value
            self.elements[name] = Measured(name, 'text', box, x, y, width, style.leading, style.leading)
            self.line, self.line_parts, self.line_visible = None, [], []

    def handle_data(self, data):
        if not self.in_body or not data:
            return
        if self.line is None:
            demand(not data.strip(), f'unrecorded body text {data!r}')
            return
        self.line_parts.append(data)
        member = self.stack[-1][1].get('data-member')
        if member:
            demand(not self.stack[-1][-1] or data.isspace(), f'{member}: hidden non-whitespace in a brand name')
            members = self.members[self.line[1]]
            members[member] = members.get(member, '') + data
        if self.fact is None and NUMERIC.search(data):
            self.untracked.append(data)
        elif self.fact is not None:
            self.fact_parts.append(data)
        if not self.stack[-1][-1]:
            self.line_visible.append(Run(data, bold=self.stack[-1][-2]))


class Reference:
    """Re-aggregate input rows independently of the builder's aggregation model."""

    def __init__(self, table, copy, external):
        groups = defaultdict(list)
        self.rows = tsv(table)
        cents_by_brand = Counter()
        self.copy = copy
        self.external = external
        self.numbers = {}
        for i, row in enumerate(self.rows, 1):
            row['row_no'] = i
            row['cents'] = int(Decimal(row['amount_usd']) * 100)
            row['year_int'] = int(row['year'])
            key = row['brand'].strip()
            groups[key].append(row)
            cents_by_brand[key] += row['cents']
        self.brands = groups
        self.year_rows = defaultdict(list)
        for row in self.rows:
            self.year_rows[row['year_int']].append(row)
        self.ranked = sorted(groups, key=lambda key: (-cents_by_brand[key], key.casefold(), key))
        self.brand_id = {key: f'brand.{i}' for i, key in enumerate(self.ranked, 1)}
        self.by_class = {kind: [key for key in self.ranked if groups[key][0]['class'] == kind]
                         for kind in CLASSES}
        self.amount = cents_by_brand
        self.largest = {key: sorted(group, key=lambda r: (-r['cents'], r['row_no']))[0]
                        for key, group in groups.items()}
        years = {row['year_int'] for row in self.rows}
        self.values = {
            'total': sum(cents_by_brand.values()),
            'n_orgs': len(groups),
            'n_grants': len(self.rows),
            'first_year': min(years),
            'last_year': max(years),
            'n_years': len(years),
            'n_countries': len({row['country'].strip() for row in self.rows if row['country'].strip()}),
            'largest_total': cents_by_brand[self.ranked[0]],
        }
        for kind, suffix in zip(CLASSES, ('news', 'journalism', 'content')):
            self.values[f'total_{suffix}'] = sum(cents_by_brand[key] for key in self.by_class[kind])
            self.values[f'n_{suffix}'] = len(self.by_class[kind])

    def number(self, identifier, value, raw):
        entry = str(value), str(raw)
        demand(self.numbers.setdefault(identifier, entry) == entry, f'conflicting reference {identifier}')
        return str(value)

    def amount_fact(self, identifier, cents, spec='compact'):
        return self.number(identifier, money(cents, spec), raw_dollars(cents))

    def plain(self, name, template, more=None):
        result = []
        if name == 'foot':
            template = template.replace('**', '')
        for literal, key, spec, conversion in Formatter().parse(template):
            result.append(literal)
            if key is None:
                continue
            demand(not conversion, f'unsupported template conversion in {name}')
            if key in MONEY_KEYS:
                spec = spec or 'compact'
                result.append(self.amount_fact(f'{key}.{spec}', self.values[key], spec))
            elif key in self.values and not spec:
                result.append(self.number(key, self.values[key], self.values[key]))
            elif key == 'largest_name' and not spec:
                result.append(self.largest[self.ranked[0]]['display_name'].strip())
            elif key == 'built' and not spec:
                stamp = self.copy['built_utc']
                result.append(self.number('built', stamp, stamp))
            elif key == 'fact' and spec in self.external:
                value, _ = self.external[spec]
                result.append(self.number(f'external.{spec}', value, value))
            elif key == 'n' and more is not None and not spec:
                result.append(self.number(f'{name}.n', len(more), len(more)))
            elif key == 'usd' and more is not None:
                spec = spec or 'compact'
                result.append(self.amount_fact(f'{name}.{spec}', sum(self.amount[k] for k in more), spec))
            else:
                raise ValueError(f'unresolved template in {name}: {key}:{spec}')
        return ''.join(result)

    def labels(self):
        return {kind: self.plain(f'labels.{kind}', self.copy['class_labels'][kind]) for kind in CLASSES}

    def rows_for(self, keys):
        return sorted(row['row_no'] for key in keys for row in self.brands[key])


def verify_node(nodes, key, ref, members, original_brand=None):
    node = nodes.get(key)
    demand(node is not None, f'missing node {key}')
    cents = sum(ref.amount[brand] for brand in members)
    demand(int(node['data-cents']) == cents, f'{key}: node amount disagrees with input cents')
    demand(int(node['data-member-count']) == len(members), f'{key}: wrong member count')
    demand([int(i) for i in node['data-input-rows'].split()] == ref.rows_for(members),
           f'{key}: node does not account for expected grant rows')
    demand(node.get('data-brand') == original_brand, f'{key}: wrong brand binding')
    return cents


def money_checks(page, nodes, ref, minimum, maximum):
    expected = {}

    def show(key, text):
        expected[key] = text

    for key in ('mast_left', 'mast_right', 'kicker', 'headline', 'sub', 'foot'):
        show(key, ref.plain(key, ref.copy[key]))
    for i, note in enumerate(ref.copy['notes'], 1):
        show(f'notes.{i}', ref.plain(f'notes.{i}', note))

    labelled = [key for key in ref.ranked if ref.brand_id[key] in nodes]
    eligible = [key for key in ref.ranked if minimum is None or ref.amount[key] >= minimum]
    target = (eligible[:maximum] if maximum is not None else
              eligible if minimum is not None else eligible[:len(labelled)])
    demand(labelled == target and (minimum is not None or maximum is not None or len(labelled) <= 70),
           'labelled brands do not match the ranked cutoff')
    labelled_set = set(labelled)
    keys = {'source'}
    verify_node(nodes, 'source', ref, ref.ranked)
    total_cents = sum(row['cents'] for row in ref.rows)
    show('source.name', 'Bill & Melinda Gates Foundation')
    show('source.amount', ref.amount_fact('source.total', total_cents))
    labels = ref.labels()
    class_cents = 0
    right_count = 0
    for kind in CLASSES:
        class_id = f'class.{kind}'
        keys.add(class_id)
        members = ref.by_class[kind]
        subtotal = verify_node(nodes, class_id, ref, members)
        class_cents += subtotal
        show(class_id + '.name', labels[kind])
        show(class_id + '.heading', labels[kind])
        show(class_id + '.amount', ref.amount_fact(class_id + '.total', subtotal))
        show(class_id + '.count', ref.number(class_id + '.n', len(members), len(members))
             + (' organisation' if len(members) == 1 else ' organisations'))
        right_cents = 0
        right_order = []
        for brand in members:
            if brand not in labelled_set:
                continue
            key = ref.brand_id[brand]
            keys.add(key)
            right_order.append(key)
            right_cents += verify_node(nodes, key, ref, [brand], brand)
            show(key + '.name', ref.largest[brand]['display_name'].strip())
            show(key + '.amount', ref.amount_fact(key + '.total', ref.amount[brand]))
            entries = ref.brands[brand]
            countries = {r['country'].strip() for r in entries}
            location = ', '.join(sorted(countries - {''}, key=lambda s: (s.casefold(), s)) +
                                 (['Country unlisted'] if '' in countries else []))
            years = sorted(r['year_int'] for r in entries)
            first = ref.number(key + '.first_year', years[0], years[0])
            last = ('–' + ref.number(key + '.last_year', years[-1], years[-1])
                    if years[-1] != years[0] else '')
            n = ref.number(key + '.n_grants', len(entries), len(entries))
            unit = 'grant' if len(entries) == 1 else 'grants'
            show(key + '.metadata', f'{location} · {n} {unit} · {first}{last}')
        gathered = [brand for brand in members if brand not in labelled_set]
        if gathered:
            key = f'more.{kind}'
            keys.add(key)
            right_order.append(key)
            right_cents += verify_node(nodes, key, ref, gathered)
            demand(nodes[key]['fill'] == f'url(#hatch-{kind})', f'{key}: gathering lacks its hatch')
            show(key + '.label', ref.plain(f'{key}.{len(gathered)}', ref.copy['more_label'], gathered))
        demand(right_cents == subtotal, f'{kind}: right nodes do not sum to class cents')
        actual_order = [path[1] for path in page.paths if path[0] == class_id]
        demand(actual_order == right_order, f'{kind}: recipient order or ribbon membership differs')
        right_count += len(right_order)
    demand(keys == set(nodes), 'extra nodes or missing class membership')
    demand(class_cents == total_cents == int(nodes['source']['data-cents']),
           'class, foundation and input totals differ')

    if ref.copy.get('table_title', '').strip():
        show('table_title', ref.plain('table_title', ref.copy['table_title']))
        ranked = ref.ranked[:10]
        demand(page.ranked == [(ref.brand_id[key], ref.largest[key]['row_no']) for key in ranked],
               'top table ranks or purpose source bindings differ from input')
        for i, key in enumerate(ranked, 1):
            prefix = f'table.{i}.'
            show(prefix + 'rank', ref.number(f'rank.{i}', i, i))
            show(prefix + 'name', ref.largest[key]['display_name'].strip())
            show(prefix + 'class', labels[ref.brands[key][0]['class']])
            show(prefix + 'total', ref.amount_fact(ref.brand_id[key] + '.total', ref.amount[key]))
    for group, value in expected.items():
        demand(page.text.get(group, '') == value, f'{group}: printed text disagrees with input or copy')
    return f'{total_cents} cents; {len(ref.rows)} grants; {len(labelled)} labels; {right_count} right nodes'


def number_checks(page, ledger, ref):
    demand(not page.untracked, f'number outside data-fact markup: {page.untracked[:1]}')
    visible_ids = {key for key, _ in page.facts}
    segment_ids = {segment['data-value-fact'] for segment in page.segments.values()}
    demand(visible_ids | segment_ids == set(ledger), 'numbers.tsv and page fact IDs differ')
    for key, value in page.facts:
        demand(ledger[key]['value'] == value and ledger[key]['how_computed'],
               f'{key}: printed value or calculation source disagrees with numbers.tsv')
    for key, expected_pair in ref.numbers.items():
        demand(key in ledger and (ledger[key]['value'], ledger[key]['raw']) == expected_pair,
               f'{key}: incorrect printed or raw numeric value')
    for key, row in ledger.items():
        if key.startswith('external.'):
            demand(row['how_computed'] == ref.external[key.removeprefix('external.')][1],
                   f'{key}: supplied source differs')
        if key not in ref.numbers:
            demand(key.startswith('literal.') and
                   row['raw'] == ('15' if row['value'] == 'XV' else row['value']),
                   f'{key}: unaccounted numeric reference')
    return (f'{len(ledger)} fact IDs, {len(page.facts)} annotated text occurrences, '
            f'{len(segment_ids)} bar segments')


def brand_coverage(text, members, nodes, ref):
    expected = {}
    for kind, brands in ref.by_class.items():
        gathered = {}
        for brand in brands:
            identifier = ref.brand_id[brand]
            name = ref.largest[brand]['display_name'].strip()
            if identifier in nodes:
                expected[identifier + '.name'] = {identifier: name}
            else:
                gathered[identifier] = name
        if gathered:
            expected[f'more.{kind}.names'] = gathered
    seen = Counter(identifier for bound in members.values() for identifier in bound)
    demand(seen == Counter(ref.brand_id.values()), 'brand coverage is missing or repeats a brand')
    demand(set(members) == set(expected), 'brand names appear in the wrong text groups')
    for group, names in expected.items():
        demand(list(members[group].items()) == list(names.items()), f'{group}: brand names or order differ')
        demand(text.get(group) == ' · '.join(names.values()), f'{group}: brand display text differs')
    labelled = sum(group.startswith('brand.') for group in expected)
    return f'{len(seen)} of {len(ref.brands)} brands named once; {labelled} labelled, {len(seen) - labelled} gathered'


def years_checks(page, segments, ref):
    if 'years_caption' not in ref.copy:
        demand('years' not in page.boxes and not segments and not any(
            key == 'years_caption' or key.startswith('year.') for key in page.text),
            'unexpected years strip without years_caption')
        return 'no years strip requested'
    years = sorted(ref.year_rows)
    keys = [f'year.{year}.{kind}' for year in years for kind in CLASSES]
    demand(list(segments) == keys, 'years strip lacks ordered year and class segments')
    demand(sum(int(bar['data-cents']) for bar in segments.values()) == ref.values['total'],
           'year bars do not sum to all input cents')
    bounds = page.boxes['years']
    flow = page.boxes['flow']
    sub = [r for r in page.elements.values() if r.group == 'sub']
    demand((not sub or bounds[1] >= max(r.y + r.height for r in sub))
           and bounds[1] + bounds[3] <= flow[1], 'years strip is out of page order')

    caption = ref.plain('years_caption', ref.copy['years_caption'])
    demand(page.text.get('years_caption', '') == caption, 'years caption differs from copy')
    expected_text = {f'year.{year}.{suffix}' for year in years for suffix in ('amount', 'tick')}
    demand(expected_text == {group for group in page.text if group.startswith('year.')},
           'missing or extra year labels')
    year_cents = {year: sum(row['cents'] for row in ref.year_rows[year]) for year in years}
    peak = max(year_cents.values())
    scale = YEAR_BAR_H / peak if peak else 0
    last_bottom = last_right = None
    for year in years:
        key = f'year.{year}'
        amount = ref.amount_fact(f'{key}.total', year_cents[year])
        tick = ref.number(f'{key}.year', year, year)
        for suffix, string in (('amount', amount), ('tick', tick)):
            demand(page.text[f'{key}.{suffix}'] == string, f'{key}: wrong {suffix} label')
        label = page.elements[f'{key}.amount:1']
        tick_rect = page.elements[f'{key}.tick:1']
        stack = [page.elements[f'{key}.{kind}'] for kind in CLASSES]
        bottom = stack[0].y + stack[0].height
        left, width = stack[0].x, stack[0].width
        demand(width > 0 and (last_bottom is None or bottom > last_bottom + EPS
                              or (close(bottom, last_bottom) and left >= last_right - EPS)),
               f'{key}: bars are out of reading order or overlap')
        last_bottom, last_right = bottom, left + width
        next_bottom = bottom
        for kind, rect in zip(CLASSES, stack):
            identifier = f'{key}.{kind}'
            bar = segments[identifier]
            rows = [r for r in ref.year_rows[year] if r['class'] == kind]
            cents = sum(row['cents'] for row in rows)
            demand(int(bar['data-cents']) == cents and bar['data-value-fact'] == identifier
                   and bar['data-input-rows'] == ' '.join(str(r['row_no']) for r in rows),
                   f'{identifier}: bar value or source rows differ')
            demand(bar['fill'] == COLOURS[kind] and rect.box == 'years'
                   and all_close((rect.width, rect.x, rect.height, rect.y + rect.height),
                                 (width, left, cents * scale, next_bottom)),
                   f'{identifier}: bar colors, common scale or stack placement differ')
            next_bottom = rect.y
            ref.amount_fact(identifier, cents, 'usd')
        center = left + width / 2
        demand(label.box == tick_rect.box == 'years'
               and all_close((label.x + label.width / 2, tick_rect.x + tick_rect.width / 2), (center, center))
               and label.y + label.height <= next_bottom - 3 + EPS and tick_rect.y >= bottom + 3 - EPS,
               f'{key}: year or amount label is out of position')
    return f'{len(years)} years, {len(segments)} segments, {sum(year_cents.values())} cents on one scale'


def contained(row, bounds):
    x, y, width, height = bounds
    return (row.x >= x - EPS and row.y >= y - EPS and row.x + row.width <= x + width + EPS
            and row.y + row.height <= y + height + EPS)


def nonoverlap(geometry):
    active = []
    text = sorted((r for r in geometry if r.kind == 'text' and r.width > EPS), key=lambda r: r.y)
    for rect in text:
        active = [r for r in active if r.y + r.height > rect.y + EPS]
        for r in active:
            same_column = r.x < rect.x + rect.width - EPS and rect.x < r.x + r.width - EPS
            demand(not same_column, f'text overlap: {r.element} and {rect.element}')
        active.append(rect)


def page_shape(boxes, maximum_ratio=None):
    x, y, width, height = boxes['page']
    if maximum_ratio is not None:
        demand(height <= maximum_ratio * width + EPS,
               f'page aspect exceeds {maximum_ratio:.1f} times its width ({width:g} × {height:g})')
    demand(x == y == 0 and width == PAGE_WIDTH and height > 0,
           f'page must start at the origin and be {PAGE_WIDTH} CSS pixels wide')
    return f'{width:g} × {height:g} CSS px ({height / width:.3f} height/width)'


def geometry_checks(geometry, page):
    demand(len(geometry) == len(page.elements) and {r.element for r in geometry} == set(page.elements),
           'geometry.tsv lacks or repeats a page text line or node')
    expected_svg = ['years', 'flow'] if 'years' in page.boxes else ['flow']
    demand([box for box, _ in page.svg] == expected_svg, 'expected one SVG in each chart box in page order')
    for box, svg in page.svg:
        width, height = page.boxes[box][2:]
        demand(all_close((float(svg['width']), float(svg['height'])), (width, height)) and
               all_close(tuple(map(float, svg['viewbox'].split())), (0, 0, width, height)),
               f'SVG does not use the {box} box dimensions without rescaling')
    nonoverlap(geometry)
    groups = defaultdict(list)
    for row in geometry:
        actual = page.elements[row.element]
        demand(row.kind == actual.kind and row.box == actual.box and
               all_close((row.x, row.y, row.width, row.height, row.min_height),
                         (actual.x, actual.y, actual.width, actual.height, actual.min_height)),
               f'{row.element}: ledger rectangle disagrees with measured markup')
        demand(contained(row, page.boxes[row.box]) and contained(row, page.boxes['page']),
               f'{row.element}: text or node leaves its box')
        demand(row.height >= row.min_height > 0 if row.kind == 'text' else row.height >= 0,
               f'{row.element}: row is shorter than its text')
        if row.kind == 'text' and row.group.startswith(('brand.', 'more.')):
            groups[row.group.rsplit('.', 1)[0]].append(row)
    label_rows = sorted((min(r.y for r in lines), max(r.y + r.height for r in lines), key)
                        for key, lines in groups.items())
    for earlier, later in zip(label_rows, label_rows[1:]):
        demand(later[0] - earlier[1] >= 3 - EPS, f'label rows too close: {earlier[2]} and {later[2]}')
    return f'{len(geometry)} measured rectangles; {len(groups)} separated right-hand labels'


def recipient_layout(geometry, page, typesetter):
    blocks = defaultdict(list)
    for row in geometry:
        if row.kind == 'text':
            blocks[row.group].append(row)
    fx, fy, fw, fh = page.boxes['flow']
    left = fx + RIGHT_TEXT_X
    right = fx + fw - RIGHT_INSET
    labels = [identifier for identifier in page.nodes if identifier.startswith('brand.')]
    amount_width = max([AMOUNT_MIN_W] + [r.width + 1 for key in labels for r in blocks[key + '.amount']])
    text_right = right - amount_width - AMOUNT_GAP
    text_area = (left, fy, text_right - left, fh)
    amount_area = (right - amount_width, fy, amount_width, fh)
    full_area = (left, fy, right - left, fh)
    inline = set()

    for identifier in labels:
        name = blocks[identifier + '.name']
        details = blocks[identifier + '.metadata']
        amounts = blocks[identifier + '.amount']
        demand(name and details and len(amounts) == 1, f'{identifier}: incomplete recipient row')
        demand(all(contained(r, text_area) for r in name + details),
               f'{identifier}: name or metadata leaves its column')
        amount, = amounts
        demand(contained(amount, amount_area) and close(amount.x + amount.width, right)
               and close(amount.y, name[0].y), f'{identifier}: amount leaves its right-aligned column')
        name_text, meta_text = (page.text[identifier + suffix] for suffix in ('.name', '.metadata'))
        combined = (typesetter.width(Run(name_text), NAME) + typesetter.width(Run(meta_text), META)
                    + 4 + INLINE_GAP)
        fits = combined <= text_area[2] + EPS and not any(c in name_text + meta_text for c in '\r\n')
        if fits:
            demand(len(name) == len(details) == 1 and close(name[0].x, left)
                   and close(details[0].x, name[0].x + name[0].width + INLINE_GAP)
                   and close(name[0].y + NAME.leading / 2 + NAME.size * .3,
                             details[0].y + META.leading / 2 + META.size * .3),
                   f'{identifier}: name and metadata fit but do not share a baseline')
            inline.add(identifier)
        else:
            demand(close(details[0].y, name[-1].y + name[-1].height)
                   and all(close(r.x, left) for r in name + details),
                   f'{identifier}: wrapped metadata is not beneath its name')

    for identifier in page.nodes:
        if not identifier.startswith('more.'):
            continue
        summary, names = blocks[identifier + '.label'], blocks[identifier + '.names']
        demand(summary and names and names[0].y >= summary[-1].y + summary[-1].height - EPS
               and all(contained(r, full_area) and close(r.x, left) for r in summary + names),
               f'{identifier}: gathered list leaves its label area')

    for kind in CLASSES:
        order = [target for source, target in page.paths if source == f'class.{kind}']
        for a, b in zip(order, order[1:]):
            if not {a, b} <= inline:
                continue
            sizes = [float(page.nodes[key]['height']) for key in (a, b)]
            if max(sizes) <= ROW_PITCH - 5:
                demand(close(blocks[b + '.name'][0].y - blocks[a + '.name'][0].y, ROW_PITCH),
                       f'{a} and {b}: recipient pitch differs from {ROW_PITCH} px')
    return f'{len(inline)} same-line labels, {len(labels) - len(inline)} wrapped; {ROW_PITCH} px normal pitch'


PATH_SHAPE = re.compile(
    r'M (\S+) (\S+) C (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) H (\S+) V (\S+) H (\S+) '
    r'C (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) Z')


def ribbon_checks(nodes, paths):
    source = nodes['source']
    scale = float(source['height']) / int(source['data-cents']) if int(source['data-cents']) else 0
    demand(close(float(source['height']), 392 if scale else 0), 'wrong foundation scale')
    endpoints = defaultdict(list)
    incoming = Counter(target for _, target in paths)
    actual_class_order = [target for sender, target in paths if sender == 'source']
    demand(actual_class_order == [f'class.{kind}' for kind in CLASSES], 'wrong foundation ribbon order')
    for (sender, target), path in paths.items():
        match = PATH_SHAPE.fullmatch(path['d'])
        demand(match is not None, f'{sender} to {target}: malformed band path')
        (x0, top0, a, ca0, b, cb1, bend, ctop1, x1, bottom1, back_bend,
         back_b, cbottom1, back_a, cbottom0, back_x0, bottom0) = map(float, match.groups())
        demand(all_close((top0, cb1, bend, b, bottom1, a, bottom0, x0),
                         (ca0, ctop1, back_bend, back_b, cbottom1, back_a, cbottom0, back_x0)),
               f'{sender} to {target}: ends are not horizontal or share different curve handles')
        origin, destination = nodes[sender], nodes[target]
        kind = target.removeprefix('class.') if sender == 'source' else sender.removeprefix('class.')
        colors = dict(zip(CLASSES, ('#C96442', '#3B4A5E', '#A9A396')))
        demand(path['fill'] == colors[kind] and path['fill-opacity'] == '.45',
               f'{sender} to {target}: unexpected ribbon color or opacity')
        width = bottom0 - top0
        demand(close(width, bottom1 - ctop1), f'{sender} to {target}: ribbon end widths differ')
        demand(all_close((x0, x1, ctop1, bottom1 - ctop1),
                         (float(origin['x']) + float(origin['width']), float(destination['x']),
                          float(destination['y']), float(destination['height']))),
               f'{sender} to {target}: ribbon does not meet its destination node')
        demand(path['data-cents'] == destination['data-cents'] and
               close(width, int(path['data-cents']) * scale),
               f'{sender} to {target}: band does not use the common dollar scale')
        demand(x0 < a < b < bend <= x1, f'{sender} to {target}: curve is not monotone in x')
        endpoints[sender].append((top0, bottom0, ctop1, bottom1, (x0, a, b, bend, x1)))
    for key, node in nodes.items():
        if key != 'source':
            demand(incoming[key] == 1, f'{key}: expected one incoming ribbon')
        if not key.startswith('class.') and key != 'source':
            continue
        start = float(node['y'])
        end = start + float(node['height'])
        last_bottom = None
        curve = None
        for top, bottom, dest_top, dest_bottom, handles in endpoints[key]:
            demand(close(top, start), f'{key}: bands do not tile their departure node')
            demand(last_bottom is None or dest_top >= last_bottom - EPS,
                   f'{key}: overlapping or crossing bands at destination')
            demand(curve is None or all_close(curve, handles), f'{key}: sibling bands diverge in x')
            start, last_bottom, curve = bottom, dest_bottom, handles
        demand(close(end, start), f'{key}: node height does not sum its ribbons')
    return f'{len(paths)} equal-width cubic bands; common scale and ordered, tiled endpoints'


def banned_words(text):
    for key, value in text.items():
        banned = BANNED.search(value)
        if banned:
            raise ValueError(f'{key}: banned wording {banned.group()}')
    return 'no banned wording in visible text'


def placeholders(text):
    copy_fields = {'mast_left', 'mast_right', 'kicker', 'headline', 'sub', 'years_caption', 'table_title', 'foot'}
    fields = ((key, value) for key, value in text.items()
              if key in copy_fields or key.startswith(('notes.', 'more.'))
              or (key.startswith('class.') and key.endswith(('.name', '.heading'))))
    for key, value in fields:
        demand(not UNRESOLVED.search(value), f'{key}: unresolved template placeholder')
    return 'no unresolved placeholders in visible text'


def compact_amounts(text):
    for key, value in text.items():
        demand(not OVERFULL_THOUSANDS.search(value), f'{key}: thousands label should use millions')
    return 'all thousands labels below $1 million after rounding'


def no_empty_quotations(text):
    for key, value in text.items():
        demand(not EMPTY_QUOTATION.search(value), f'{key}: empty quotation')
    return 'no empty quotations in visible text'


def table_presence(page, enabled):
    if enabled:
        demand('table' in page.boxes and page.tables == ['table'] and page.ranked,
               'requested largest-recipients table is missing')
        return 'largest-recipients table enabled by copy'
    demand('table' not in page.boxes and not page.tables and not page.ranked and not any(
        key == 'table_title' or key.startswith('table.') for key in page.text),
        'unexpected largest-recipients table without a title')
    return 'largest-recipients table omitted'


def quotations(text, ref):
    quotes = {key: value for key, value in text.items() if re.fullmatch(r'table\.\d+\.purpose', key)}
    top = ref.ranked[:10] if ref.copy.get('table_title', '').strip() else []
    expected_quotes = 0
    for i, brand in enumerate(top, 1):
        source = ref.largest[brand]['purpose']
        if not source.strip():
            demand(f'table.{i}.purpose' not in quotes, f'rank {i}: quotation differs from blank purpose')
            continue
        expected_quotes += 1
        if len(source) <= 150:
            expected = source
        else:
            # Split on the last legal word boundary at or before character 150.
            end = max((j for j in range(151) if source[j].isspace()), default=0)
            expected = source[:end].rstrip() + '…'
        demand(quotes.get(f'table.{i}.purpose') == '“' + expected + '”',
               f'rank {i}: quotation differs from the required verbatim prefix')
    demand(len(quotes) == expected_quotes, 'quotation differs from requested grant purpose rows')
    return f'{len(quotes)} verbatim purpose quotations'


def jobs_checks(manifest, out):
    demand(len(manifest) == 1, 'jobs.json must contain one job')
    job, = manifest
    demand(set(job) == {'html', 'png', 'width', 'height', 'scale'}
           and (job['width'], job['height'], job['scale']) == (PAGE_WIDTH, None, 2),
           'capture settings differ from the brief')
    path = Path(job['html'])
    demand(not path.is_absolute() and path.name == FILES[0] and
           path.with_suffix('.png').as_posix() == job['png'], 'wrong or absolute path in capture job')
    demand(path.resolve() == (out / FILES[0]).resolve(), 'capture paths do not resolve from the build directory')
    return f'one {PAGE_WIDTH} px, 2× capture job'


def artifacts(path):
    demand({p.name for p in path.iterdir()} - {'check.txt'} == set(FILES),
           'build outputs do not have the expected file set')
    return {name: (path / name).read_bytes() for name in FILES}


def compare(left, right):
    for name in FILES:
        demand(left[name] == right[name], f'bytes differ in {name}')
    return f'{len(FILES)} output files are byte-identical'


def duplicate_geometry(geometry):
    others = [r for r in geometry if r.kind == 'text' and r.width > EPS]
    names = {r.group.removesuffix('.name'): r for r in others if re.fullmatch(r'brand\.\d+\.name:1', r.element)}
    details = (r for r in others if re.fullmatch(r'brand\.\d+\.metadata:1', r.element))
    for b in details:
        a = names[b.group.removesuffix('.metadata')]
        if a.y <= b.y < a.y + a.height and a.x < b.x:
            return [replace(r, x=a.x) if r.element == b.element else r for r in geometry]
    a, b = others[:2]
    return [replace(r, x=a.x, y=a.y) if r.element == b.element else r for r in geometry]


def misplaced_label(geometry):
    element = next((r.element for r in geometry if re.fullmatch(r'brand\.\d+\.amount:1', r.element)), None)
    if element is None:
        element = next(r.element for r in geometry if re.fullmatch(r'more\.\w+\.names:1', r.element))
    return [replace(r, x=r.x + 10) if r.element == element else r for r in geometry]


def altered_path(paths):
    edited = {key: dict(value) for key, value in paths.items()}
    path = next(iter(edited.values()))
    match = PATH_SHAPE.fullmatch(path['d'])
    # Move the whole bottom edge at the destination, retaining horizontal handles.
    for group in (13, 10):
        start, end = match.span(group)
        path['d'] = path['d'][:start] + str(float(match[group]) + 1) + path['d'][end:]
    return edited


def run_check(name, normal, control, expected_error=None):
    passed = controlled = True
    try:
        detail = normal()
    except (ValueError, KeyError, OSError, IndexError, TypeError) as exc:
        detail = str(exc)
        passed = False
    try:
        control()
    except (ValueError, KeyError, OSError, IndexError, TypeError) as exc:
        controlled = expected_error is None or expected_error in str(exc)
        control_detail = str(exc)
    else:
        controlled = False
        control_detail = 'planted fault did not fail'
    detail = ' '.join(detail.split())
    control_detail = ' '.join(control_detail.split())
    return passed and controlled, (f'{"PASS" if passed else "FAIL"} | {name} | {detail} | '
                                   f'control: {"PASS" if controlled else "FAIL"} ({control_detail})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--table', type=Path, required=True)
    parser.add_argument('--copy', type=Path, required=True)
    parser.add_argument('--facts', type=Path)
    parser.add_argument('--out', type=Path, required=True, help='directory of the first build')
    parser.add_argument('--compare', type=Path, help='second output with the same relative job path')
    parser.add_argument('--label-min', type=parse_cents)
    parser.add_argument('--max-labelled', type=int)
    args = parser.parse_args()
    try:
        source = (args.out / FILES[0]).read_text(encoding='utf-8')
        _, fonts = font_faces(HERE / 'input/card_style.css')
        typesetter = Typesetter(fonts)
        page = PageParser(source, typesetter)
        geometry = read_geometry(args.out / 'geometry.tsv')
        number_rows = tsv(args.out / 'numbers.tsv')
        ledger = {r['id']: r for r in number_rows}
        text_rows = tsv(args.out / 'text.tsv')
        text = {r['element']: r['text'] for r in text_rows}
        ref = Reference(args.table, read_copy(args.copy), read_external(args.facts))
        minimum = args.label_min
        jobs = json.loads((args.out / 'jobs.json').read_text(encoding='utf-8'))

        def check_money(nodes=page.nodes):
            # The numeric check uses the reference assembled by the successful amount check.
            previous = ref.numbers
            ref.numbers = {}
            try:
                return money_checks(page, nodes, ref, minimum, args.max_labelled)
            except (ValueError, KeyError, OSError, IndexError, TypeError):
                ref.numbers = previous
                raise

        def check_numbers(numbers=ledger):
            demand(len(ledger) == len(number_rows), 'duplicate number ID in ledger')
            return number_checks(page, numbers, ref)

        def check_text_ledger(actual=page.text):
            demand(text == actual and len(text) == len(text_rows), 'text.tsv differs from actual visible strings')
            return f'{len(text)} text elements agree with HTML and SVG'

        faulty_nodes = {key: dict(node) for key, node in page.nodes.items()}
        faulty_nodes['source']['data-cents'] = str(int(faulty_nodes['source']['data-cents']) + 1)
        faulty_ledger = {key: dict(row) for key, row in ledger.items()}
        faulty_ledger['source.total']['value'] = '$0'
        bad_words = dict(page.text) | {'source.name': 'foundation influence'}
        bad_placeholder = dict(page.text) | {'headline': '{unknown}'}
        changed_quote = dict(page.text) | {'table.1.purpose': '“A changed purpose”'}
        bad_jobs = [dict(jobs[0], width=PAGE_WIDTH - 1)]
        x, y, width, _ = page.boxes['page']
        tall_boxes = page.boxes | {'page': (x, y, width, 2 * width + 1)}
        is_real_profile = minimum == 100_000_000 and args.max_labelled == 80
        table_enabled = bool(ref.copy.get('table_title', '').strip())
        missing_brand = {group: dict(names) for group, names in page.members.items()}
        first_group = next(iter(missing_brand), None)
        if first_group:
            missing_brand[first_group].pop(next(iter(missing_brand[first_group])))
        if page.segments:
            segment, value = next(iter(page.segments.items()))
            bad_segments = page.segments | {segment: dict(value, **{'data-cents': str(int(value['data-cents']) + 1)})}
            years_fault = 'year bars do not sum'
        else:
            bad_segments = {'year.planted': {}}
            years_fault = 'unexpected years strip' if 'years_caption' not in ref.copy else 'lacks ordered'

        checks = [
            run_check('page shape', lambda: page_shape(page.boxes, 2.0 if is_real_profile else None),
                      lambda: page_shape(tall_boxes, 2.0), 'page aspect exceeds'),
            run_check('money and grant counts', check_money, lambda: check_money(faulty_nodes), 'input cents'),
            run_check('organisation names', lambda: brand_coverage(page.text, page.members, page.nodes, ref),
                      lambda: brand_coverage(page.text, missing_brand, page.nodes, ref), 'brand coverage'),
            run_check('years strip', lambda: years_checks(page, page.segments, ref),
                      lambda: years_checks(page, bad_segments, ref), years_fault),
            run_check('numeric markup and ledger', check_numbers, lambda: check_numbers(faulty_ledger),
                      'printed value'),
            run_check('text geometry', lambda: geometry_checks(geometry, page),
                      lambda: nonoverlap(duplicate_geometry(geometry)), 'text overlap'),
            run_check('recipient columns', lambda: recipient_layout(geometry, page, typesetter),
                      lambda: recipient_layout(misplaced_label(geometry), page, typesetter), 'leaves its'),
            run_check('ribbon geometry', lambda: ribbon_checks(page.nodes, page.paths),
                      lambda: ribbon_checks(page.nodes, altered_path(page.paths)), 'ribbon end widths differ'),
            run_check('text ledger', check_text_ledger, lambda: check_text_ledger(bad_words), 'text.tsv differs'),
            run_check('words', lambda: banned_words(page.text), lambda: banned_words(bad_words), 'banned wording'),
            run_check('resolved templates', lambda: placeholders(page.text), lambda: placeholders(bad_placeholder),
                      'unresolved template'),
            run_check('compact money', lambda: compact_amounts(page.text),
                      lambda: compact_amounts(page.text | {'planted': '$1,000K'}), 'should use millions'),
            run_check('empty quotations', lambda: no_empty_quotations(page.text),
                      lambda: no_empty_quotations(page.text | {'planted': '“ ”'}), 'empty quotation'),
            run_check('table display', lambda: table_presence(page, table_enabled),
                      lambda: table_presence(page, not table_enabled), 'largest-recipients table'),
            run_check('purpose prefixes', lambda: quotations(page.text, ref), lambda: quotations(changed_quote, ref),
                      'quotation differs'),
            run_check('capture job', lambda: jobs_checks(jobs, args.out), lambda: jobs_checks(bad_jobs, args.out),
                      'capture settings'),
        ]
        if args.compare:
            left, right = artifacts(args.out), artifacts(args.compare)
            corrupted = right | {'jobs.json': right['jobs.json'] + b' '}
            checks.append(run_check('determinism', lambda: compare(left, right),
                                    lambda: compare(left, corrupted), 'bytes differ'))
    except (ValueError, KeyError, OSError, IndexError, TypeError, csv.Error) as exc:
        checks = [(False, f'FAIL | check input | {exc} | control: FAIL (input could not be checked)')]
    output = '\n'.join(line for _, line in checks) + '\n'
    with (args.out / 'check.txt').open('x', encoding='utf-8') as stream:
        stream.write(output)
    print(output, end='')
    return 0 if all(passed for passed, _ in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
