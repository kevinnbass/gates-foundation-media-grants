"""Build the grant flow HTML and its measurement ledgers."""

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass, replace
from html import escape
import json
import os
from pathlib import Path
from string import Formatter
import sys

# Isolated Python does not add the script directory to the import path.
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

from grants import (
    CLASSES, NUMBER_FIELDS, Facts, Run, aggregate, markup, metrics, money, parse_cents,
    purpose_prefix, read_copy, read_external, read_grants, template_runs,
)
from typography import Block, Style, Typesetter, font_faces

PAGE_WIDTH = 1600
MARGIN = 48
BOX_WIDTH = PAGE_WIDTH - 2 * MARGIN
TARGET_HEIGHT = 2375
MAX_LABELLED = 70
BAND_PX = 392
SOURCE_X, SOURCE_W = 212, 17
CLASS_X, CLASS_W = 459, 17
RIGHT_X, RIGHT_W = 630, 15
CLASS_TEXT_X, CLASS_TEXT_W = 295, 154
RIGHT_TEXT_X = 663
RIGHT_INSET = 28
RIGHT_LABEL_W = BOX_WIDTH - RIGHT_TEXT_X - RIGHT_INSET
BEND_X = 283
ROW_PITCH = 30
INLINE_GAP = 12
AMOUNT_GAP = 16
AMOUNT_MIN_W = 100
GATHERED_GAP = 3
YEAR_INSET = 28
YEAR_BAR_H = 59
COLOURS = dict(zip(CLASSES, ('#C96442', '#3B4A5E', '#A9A396')))
INK = dict(zip(CLASSES, ('news-text', 'journalism-text', 'content-text')))
GEOMETRY_FIELDS = ('element', 'kind', 'box', 'x', 'y', 'width', 'height', 'min_height')
TABLE_FIXED_COLUMNS = (66, 278, 205, 120)
TABLE_COLUMNS = (*TABLE_FIXED_COLUMNS, BOX_WIDTH - 56 - sum(TABLE_FIXED_COLUMNS))
TABLE_TITLES = ('Rank', 'Recipient', 'Category', 'Total', 'Purpose of largest grant')

MAST = Style(15, 22, 700, caps=True, ink='mast')
KICKER = Style(16, 22, 700, caps=True, ink='kicker')
HEADLINE = Style(56, 68, 700, 'Noto Serif')
SUB = Style(22, 31, ink='sub')
TITLE = Style(30, 41, 700, 'Noto Serif')
FOOT = Style(16, 23, ink='foot')
NAME = Style(20, 25, 700)
AMOUNT = Style(20, 25, 700, 'Noto Serif')
META = Style(15, 20, ink='metadata')
GATHERED = Style(14, 20, ink='metadata')
YEAR_CAPTION = Style(16, 22, 700)
YEAR_AMOUNT = Style(16, 20, 700, 'Noto Serif')
YEAR_TICK = Style(14, 17, 700, ink='metadata')
SOURCE_NAME = Style(23, 29, 700)
SOURCE_AMOUNT = Style(35, 46, 700, 'Noto Serif')
CLASS_NAME = Style(19, 24, 700)
CLASS_AMOUNT = Style(24, 31, 700, 'Noto Serif')
TABLE_HEAD = Style(14, 20, 700, caps=True)
TABLE_NAME = Style(18, 23, 700)
TABLE_DATA = Style(17, 22)
TABLE_QUOTE = Style(16, 21, ink='quote')


def px(value):
    return f'{value:.9f}'.rstrip('0').rstrip('.') or '0'


def position(x, y, width=None, height=None):
    properties = [('left', x), ('top', y), ('width', width), ('height', height)]
    return ''.join(f'{key}:{px(value)}px;' for key, value in properties if value is not None)


def box_attributes(name, x, y, width, height):
    return f'data-box="{name}" style="{position(x, y, width, height)}"'


class Canvas:
    def __init__(self):
        self.geometry = []
        self.text = {}
        self.fact_ids = set()

    def bounds(self, element, kind, box, x, y, width, height, min_height=0):
        self.geometry.append((element, kind, box, *(px(n) for n in (x, y, width, height, min_height))))

    def draw(self, block, x, y, width, box='page', origin=(0, 0), svg=False,
             align='left', tag='div'):
        if not block.lines:
            return ''
        if block.element in self.text:
            raise ValueError(f'duplicate layout element {block.element}')
        self.text[block.element] = block.text
        ox, oy = origin
        lines = []
        style = block.style
        for i, line in enumerate(block.lines, 1):
            offset = {'left': 0, 'right': width - line.width,
                      'center': (width - line.width) / 2}[align]
            line_x = x + offset
            line_y = y + (i - 1) * style.leading
            element = f'{block.element}:{i}'
            self.bounds(element, 'text', box, line_x, line_y, line.width, style.leading, style.leading)
            self.fact_ids.update(run.fact for run in line.runs if run.fact)
            content = ''.join(markup(run, svg) for run in line.runs)
            separator = ''.join(markup(run, svg) for run in line.separator)
            common = f'data-element="{element}" data-group="{block.element}"'
            if svg:
                base_y = line_y + style.leading * 0.5 + style.size * 0.3
                hidden = f'<tspan class="break">{separator}</tspan>' if separator else ''
                anchor = {'left': 'start', 'right': 'end', 'center': 'middle'}[align]
                anchor_x = {'left': x, 'right': x + width, 'center': x + width / 2}[align]
                lines.append(f'<text {common} class="{style.ink}" xml:space="preserve" '
                             f'x="{px(anchor_x - ox)}" y="{px(base_y - oy)}" '
                             f'text-anchor="{anchor}" style="{style.css()}">'
                             f'{content}{hidden}</text>')
            else:
                hidden = f'<span class="break">{separator}</span>' if separator else ''
                lines.append(f'<span {common} class="line" '
                             f'style="{position(line_x - x, line_y - y)}">{content}{hidden}</span>')
        markup_lines = ''.join(lines)
        if svg:
            return markup_lines
        return (f'<{tag} class="text-block {style.ink}" '
                f'style="{position(x - ox, y - oy, width, block.height)}{style.css()}">'
                f'{markup_lines}</{tag}>')


@dataclass
class Recipient:
    identifier: str
    members: tuple
    cents: int
    name: Block
    amount: Block | None
    details: Block
    details_x: float
    details_y: float
    body_height: float
    height: float
    center: float = 0


@dataclass
class Group:
    kind: str
    entries: list[Recipient]
    cents: int
    class_blocks: tuple[Block, ...]
    class_y: float
    heading: Block
    heading_y: float
    center: float


class Figure:
    def __init__(self, rows, brands, copy, external, fonts):
        self.rows = rows
        self.brands = brands
        self.copy = copy
        self.external = external
        self.values = metrics(rows, brands)
        self.facts = Facts()
        self.type = Typesetter(fonts)
        self.canvas = Canvas()
        self.identifiers = {brand.key: f'brand.{i}' for i, brand in enumerate(brands, 1)}
        self.total = self.values['total'][0]
        self.scale = BAND_PX / self.total if self.total else 0
        self.labels = {kind: self.template(f'labels.{kind}', copy['class_labels'][kind])
                       for kind in CLASSES}
        fields = {field for _, field, _, _ in Formatter().parse(copy['more_label'])}
        if not {'n', 'usd'} <= fields:
            raise ValueError('more_label must include {n} and {usd} with an optional money format')
        template_runs(Facts(), 'more_label', copy['more_label'], self.values, brands[0].name,
                      copy['built_utc'], external, (0, 0, CLASSES[0]))

    def template(self, key, text=None, more=None):
        return template_runs(self.facts, key, self.copy[key] if text is None else text,
                             self.values, self.brands[0].name, self.copy['built_utc'], self.external, more)

    def annotate(self, key, text, source):
        return self.facts.annotate(key, text, source)

    def block(self, key, runs, style, width):
        return self.type.block(key, runs, style, width)

    def from_copy(self, key, style, width):
        return self.block(key, self.template(key), style, width)

    def header(self):
        c = self.canvas
        mast_w = (BOX_WIDTH - 32) / 2
        left = self.from_copy('mast_left', MAST, mast_w)
        right = self.from_copy('mast_right', MAST, mast_w)
        y = 27
        parts = [c.draw(left, MARGIN, y, mast_w),
                 c.draw(right, PAGE_WIDTH - MARGIN - mast_w, y, mast_w, align='right')]
        y += max(left.height, right.height) + 12
        parts.append(f'<div class="rule" style="{position(MARGIN, y, BOX_WIDTH)}"></div>')
        y += 21
        for key, style, width, gap, tag in (
            ('kicker', KICKER, BOX_WIDTH, 5, 'div'),
            ('headline', HEADLINE, BOX_WIDTH - 25, 11, 'h1'),
            ('sub', SUB, BOX_WIDTH - 112, 21, 'p'),
        ):
            block = self.from_copy(key, style, width)
            parts.append(c.draw(block, MARGIN, y, width, tag=tag))
            y += block.height + (gap if block.lines else 0)
        return '<header>' + ''.join(parts) + '</header>', y

    def prepare_footer(self):
        notes = [self.block(f'notes.{i}', self.template(f'notes.{i}', note), FOOT, BOX_WIDTH)
                 for i, note in enumerate(self.copy['notes'], 1)]
        foot = self.from_copy('foot', FOOT, BOX_WIDTH)
        return notes, foot, sum(note.height + 3 for note in notes if note.lines) + foot.height + 41

    def footer(self, y, notes, foot):
        parts = []
        y += 13
        for note in notes:
            parts.append(self.canvas.draw(note, MARGIN, y, BOX_WIDTH, tag='p'))
            if note.lines:
                y += note.height + 3
        parts.append(f'<div class="rule" style="{position(MARGIN, y, BOX_WIDTH)}"></div>')
        parts.append(self.canvas.draw(foot, MARGIN, y + 10, BOX_WIDTH, tag='p'))
        return '<footer>' + ''.join(parts) + '</footer>'

    def draw_years(self, y):
        grouped = defaultdict(lambda: defaultdict(list))
        for row in self.rows:
            grouped[row.year][row.kind].append(row)
        years = sorted(grouped)
        amounts = {year: sum(row.cents for rows in grouped[year].values() for row in rows)
                   for year in years}
        peak = max(amounts.values())
        scale = YEAR_BAR_H / peak if peak else 0
        c = self.canvas
        origin = (MARGIN, y)
        width = BOX_WIDTH - 2 * YEAR_INSET
        caption = self.from_copy('years_caption', YEAR_CAPTION, width)
        parts = [c.draw(caption, MARGIN + YEAR_INSET, y + 14, width, 'years', origin, svg=True)]

        totals = {year: self.facts.amount(f'year.{year}.total', total,
                                         f'sum amount_usd for {year}')
                  for year, total in amounts.items()}
        min_slot = max(86, max(self.type.width(run, YEAR_AMOUNT) for run in totals.values()) + 18)
        per_row = max(1, min(len(years), int(width // min_slot)))
        slot = width / per_row
        bar_w = min(92, slot * .55)
        baseline = 14 + caption.height + 87
        for start in range(0, len(years), per_row):
            for i, year in enumerate(years[start:start + per_row]):
                key = f'year.{year}'
                x = YEAR_INSET + i * slot
                left = x + (slot - bar_w) / 2
                bottom = baseline
                for kind in CLASSES:
                    rows = grouped[year][kind]
                    cents = sum(row.cents for row in rows)
                    height = cents * scale
                    bottom -= height
                    identifier = f'{key}.{kind}'
                    fact = self.facts.amount(identifier, cents,
                                             f'sum amount_usd for {year} and {kind}', 'usd')
                    c.fact_ids.add(fact.fact)
                    row_ids = ' '.join(str(row.index) for row in rows)
                    c.bounds(identifier, 'bar', 'years', MARGIN + left, y + bottom, bar_w, height)
                    parts.append(f'<rect data-segment="{identifier}" data-value-fact="{fact.fact}" '
                                 f'data-cents="{cents}" data-input-rows="{row_ids}" fill="{COLOURS[kind]}" '
                                 f'x="{px(left)}" y="{px(bottom)}" width="{px(bar_w)}" height="{px(height)}"/>')
                amount = self.block(key + '.amount', [totals[year]], YEAR_AMOUNT, slot - 10)
                tick = self.block(key + '.tick', [self.facts.number(key + '.year', year, year, 'grant year')],
                                  YEAR_TICK, slot - 10)
                parts.append(c.draw(amount, MARGIN + x, y + bottom - 4 - amount.height, slot,
                                    'years', origin, svg=True, align='center'))
                parts.append(c.draw(tick, MARGIN + x, y + baseline + 5, slot,
                                    'years', origin, svg=True, align='center'))
            baseline += 113
        height = baseline - 113 + 5 + YEAR_TICK.leading + 8
        return (f'<section class="box" {box_attributes("years", MARGIN, y, BOX_WIDTH, height)}>'
                f'<svg width="{BOX_WIDTH}" height="{height}" viewBox="0 0 {BOX_WIDTH} {height}" '
                f'xmlns="http://www.w3.org/2000/svg" aria-label="Grants by year">'
                f'{"".join(parts)}</svg></section>'), height

    def prepare_table(self):
        widths = [width - 16 for width in TABLE_COLUMNS]
        title = self.from_copy('table_title', TITLE, BOX_WIDTH - 56)
        heads = [self.block(f'table.head.{i}', [Run(text)], TABLE_HEAD, width)
                 for i, (text, width) in enumerate(zip(TABLE_TITLES, widths))]
        table_rows = []
        for i, brand in enumerate(self.brands[:10], 1):
            key = f'table.{i}'
            prefix, cut = purpose_prefix(brand.largest.purpose)
            quote = '“' + prefix + ('…' if cut else '') + '”' if brand.largest.purpose.strip() else ''
            fields = (
                [self.facts.number(f'rank.{i}', i, i, 'rank by aggregate brand dollars')],
                self.annotate(key + '.name', brand.name, f'grant data row {brand.largest.index} display_name'),
                self.labels[brand.kind],
                [self.facts.amount(self.identifiers[brand.key] + '.total', brand.cents,
                                   f'sum amount_usd for brand {brand.key}')],
                self.annotate(key + '.purpose', quote, f'grant data row {brand.largest.index} purpose'),
            )
            styles = (TABLE_DATA, TABLE_NAME, TABLE_DATA, AMOUNT, TABLE_QUOTE)
            keys = ('rank', 'name', 'class', 'total', 'purpose')
            cells = [self.block(f'{key}.{name}', runs, style, width)
                     for name, runs, style, width in zip(keys, fields, styles, widths)]
            table_rows.append((brand, cells, max(cell.height for cell in cells) + 10))
        head_height = max(block.height for block in heads) + 9
        height = 23 + title.height + 10 + head_height + sum(row[2] for row in table_rows) + 14
        return title, heads, head_height, table_rows, height

    def draw_table(self, y, title, heads, head_height, table_rows, height):
        x = MARGIN + 28
        y_table = y + 23 + title.height + 10
        c = self.canvas
        parts = [f'<section class="box" {box_attributes("table", MARGIN, y, BOX_WIDTH, height)}>',
                 c.draw(title, x, y + 23, BOX_WIDTH - 56, 'table', (MARGIN, y), tag='h2'),
                 f'<table class="grants-table" aria-label="Largest recipients" '
                 f'style="{position(28, y_table - y, sum(TABLE_COLUMNS), height - (y_table - y) - 14)}">']

        def cells(blocks, row_y, table_tag):
            offset = 0
            content = []
            for col, (block, width) in enumerate(zip(blocks, TABLE_COLUMNS)):
                align = 'right' if col == 3 else 'left'
                scope = ' scope="col"' if table_tag == 'th' else ''
                inside = c.draw(block, x + offset, row_y + 5, width - 16,
                                'table', (x + offset, row_y), align=align)
                content.append(f'<{table_tag}{scope} style="{position(offset, 0, width)}">'
                               f'{inside}</{table_tag}>')
                offset += width
            return ''.join(content)

        parts.append(f'<thead><tr style="{position(0, 0, sum(TABLE_COLUMNS), head_height)}">'
                     f'{cells(heads, y_table, "th")}</tr></thead><tbody>')
        offset = head_height
        for brand, blocks, row_height in table_rows:
            # The row border is drawn with a pseudo-element so it does not move its text.
            attrs = f'data-ranked="{self.identifiers[brand.key]}" data-purpose-row="{brand.largest.index}"'
            parts.append(f'<tr {attrs} style="{position(0, offset, sum(TABLE_COLUMNS), row_height)}">'
                         f'{cells(blocks, y_table + offset, "td")}</tr>')
            offset += row_height
        parts.append('</tbody></table></section>')
        return ''.join(parts)

    def right_entry(self, kind, members, amount_width, gathered=False):
        cents = sum(member.cents for member in members)
        if gathered:
            key = f'more.{kind}'
            runs = self.template(f'{key}.{len(members)}', self.copy['more_label'],
                                 (len(members), cents, kind))
            name = self.block(key + '.label', runs, NAME, RIGHT_LABEL_W)
            names = []
            for brand in members:
                if names:
                    names.append(Run(' · '))
                names.extend(self.member_name(brand))
            details = self.block(key + '.names', names, GATHERED, RIGHT_LABEL_W)
            height = max(ROW_PITCH, name.height + 5, cents * self.scale + 5)
            return Recipient(key, tuple(members), cents, name, None, details, 0,
                             name.height + GATHERED_GAP, name.height,
                             height + GATHERED_GAP + details.height)

        brand, = members
        key = self.identifiers[brand.key]
        how = f'sum amount_usd for brand {brand.key}'
        run = self.facts.amount(key + '.total', cents, how)
        if amount_width + AMOUNT_GAP + 55 > RIGHT_LABEL_W:
            raise ValueError(f'{brand.key}: total is wider than the chart label area')
        column_w = RIGHT_LABEL_W - amount_width - AMOUNT_GAP
        name = self.block(key + '.name', self.member_name(brand), NAME, column_w)
        amount = self.block(key + '.amount', [run], AMOUNT, amount_width)
        grants = len(brand.rows)
        first, last = brand.years
        meta = self.annotate(key + '.country', brand.countries, f'country of grant rows for brand {brand.key}')
        meta += [Run(' · '), self.facts.number(key + '.n_grants', grants, grants, f'count grant rows for brand {brand.key}'),
                 Run(' grant · ' if grants == 1 else ' grants · '),
                 self.facts.number(key + '.first_year', first, first, f'minimum year for brand {brand.key}')]
        if last != first:
            meta += [Run('–'), self.facts.number(key + '.last_year', last, last, f'maximum year for brand {brand.key}')]
        details = self.block(key + '.metadata', meta, META, column_w)
        if (len(name.lines) == len(details.lines) == 1
                and name.lines[0].width + INLINE_GAP + details.lines[0].width <= column_w):
            details_x = name.lines[0].width + INLINE_GAP
            details_y = (NAME.leading - META.leading) / 2 + (NAME.size - META.size) * .3
        else:
            details_x = 0
            details_y = name.height
        body_height = max(name.height, amount.height, details_y + details.height)
        return Recipient(key, (brand,), cents, name, amount, details, details_x, details_y,
                         body_height, max(ROW_PITCH, body_height + 5, cents * self.scale + 5))

    def member_name(self, brand):
        key = self.identifiers[brand.key]
        runs = self.annotate(key + '.name', brand.name,
                             f'grant data row {brand.largest.index} display_name')
        return [replace(run, member=key) for run in runs]

    def amount_width(self, selected):
        return max([AMOUNT_MIN_W] + [
            self.type.width(Run(money(brand.cents)), AMOUNT) + 3 for brand in selected])

    def plan_chart(self, selected):
        chosen = {brand.key for brand in selected}
        amount_width = self.amount_width(selected)
        cursor = 22
        groups = []
        for kind in CLASSES:
            all_brands = [brand for brand in self.brands if brand.kind == kind]
            labelled = [brand for brand in all_brands if brand.key in chosen]
            rest = [brand for brand in all_brands if brand.key not in chosen]
            entries = [self.right_entry(kind, (brand,), amount_width) for brand in labelled]
            if rest:
                entries.append(self.right_entry(kind, rest, amount_width, gathered=True))
            cents = sum(brand.cents for brand in all_brands)
            n_orgs = len(all_brands)
            key = f'class.{kind}'
            colored_name = replace(CLASS_NAME, ink=INK[kind])
            class_blocks = (
                self.block(key + '.name', self.labels[kind], colored_name, CLASS_TEXT_W),
                self.block(key + '.amount',
                           [self.facts.amount(key + '.total', cents, f'sum amount_usd for {kind}')],
                           CLASS_AMOUNT, CLASS_TEXT_W),
                self.block(key + '.count', [
                    self.facts.number(key + '.n', n_orgs, n_orgs, f'count distinct brand for {kind}'),
                    Run(' organisation' if n_orgs == 1 else ' organisations'),
                ], META, CLASS_TEXT_W),
            )
            heading_style = Style(15, 21, 700, caps=True, ink=INK[kind])
            heading = self.block(key + '.heading', self.labels[kind], heading_style, RIGHT_LABEL_W)
            class_height = sum(block.height for block in class_blocks)
            rows_height = sum(entry.height for entry in entries)
            rows_y = cursor + max(heading.height + 4,
                                  class_height + 9 - (rows_height - cents * self.scale) / 2)
            center = rows_y + rows_height / 2
            class_y = center - cents * self.scale / 2 - class_height - 7
            groups.append(Group(kind, entries, cents, class_blocks, class_y, heading, cursor, center))
            for entry in entries:
                band_area = (entry.height if entry.amount else
                             entry.height - GATHERED_GAP - entry.details.height)
                entry.center = rows_y + band_area / 2
                rows_y += entry.height
            cursor = rows_y + 14
        return groups, cursor + 7, amount_width

    def choose_chart(self, budget, minimum, maximum):
        brands = self.brands if minimum is None else [b for b in self.brands if b.cents >= minimum]
        if minimum is not None or maximum is not None:
            return self.plan_chart(brands if maximum is None else brands[:maximum])
        limit = min(MAX_LABELLED, len(brands))
        count = min(limit, max(0, int((budget - 240) / ROW_PITCH)))
        planned = self.plan_chart(brands[:count])
        height = planned[1]
        while count and height > budget:
            count -= 1
            planned = self.plan_chart(brands[:count])
            height = planned[1]
        while count < limit:
            candidate = self.plan_chart(brands[:count + 1])
            if candidate[1] > budget:
                break
            count += 1
            planned = candidate
        return planned

    def draw_chart(self, y, groups, height, amount_width):
        c = self.canvas
        origin = (MARGIN, y)

        def svg_text(block, x, top, width, align='left'):
            return c.draw(block, MARGIN + x, y + top, width, 'flow', origin, svg=True, align=align)

        def node(identifier, x, top, width, cents, fill, members, brand=''):
            thickness = cents * self.scale
            c.bounds(identifier, 'node', 'flow', MARGIN + x, y + top, width, thickness)
            row_ids = ' '.join(str(index) for index in sorted(r.index for b in members for r in b.rows))
            brand_attr = f' data-brand="{escape(brand)}"' if brand else ''
            return (f'<rect data-node="{identifier}" data-cents="{cents}" data-input-rows="{row_ids}" '
                    f'data-member-count="{len(members)}"{brand_attr} fill="{fill}" '
                    f'x="{px(x)}" y="{px(top)}" width="{px(width)}" height="{px(thickness)}"/>')

        patterns = []
        for kind, color in COLOURS.items():
            patterns.append(f'<pattern id="hatch-{kind}" width="5" height="5" '
                            f'patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                            f'<rect width="5" height="5" fill="white"/>'
                            f'<path d="M 0 0 V 5" stroke="{color}" stroke-width="2"/></pattern>')

        source_center = (groups[0].center + groups[-1].center) / 2
        source_top = max(19, min(height - 19 - self.total * self.scale,
                                 source_center - self.total * self.scale / 2))
        source_center = source_top + self.total * self.scale / 2
        source_text_w = SOURCE_X - 24 - 17
        source_blocks = (
            self.block('source.name', [Run('Bill & Melinda Gates Foundation')], SOURCE_NAME, source_text_w),
            self.block('source.amount', [self.facts.amount('source.total', self.total,
                        'sum amount_usd of all grant rows')], SOURCE_AMOUNT, source_text_w),
        )
        top = max(15, min(source_center - sum(b.height for b in source_blocks) / 2,
                          height - sum(b.height for b in source_blocks) - 15))
        labels = []
        for block in source_blocks:
            labels.append(svg_text(block, 24, top, source_text_w))
            top += block.height

        nodes = [node('source', SOURCE_X, source_top, SOURCE_W, self.total, '#141413', self.brands)]
        ribbons = []
        next_source = source_top
        for group in groups:
            kind = group.kind
            class_id = f'class.{kind}'
            class_width = group.cents * self.scale
            class_top = group.center - class_width / 2
            ribbons.append(ribbon('source', class_id, group.cents, self.scale, COLOURS[kind],
                                  SOURCE_X + SOURCE_W, next_source, BEND_X, CLASS_X, class_top))
            next_source += class_width
            members = tuple(member for entry in group.entries for member in entry.members)
            nodes.append(node(class_id, CLASS_X, class_top, CLASS_W, group.cents, COLOURS[kind], members))
            top = group.class_y
            for block in group.class_blocks:
                labels.append(svg_text(block, CLASS_TEXT_X, top, CLASS_TEXT_W))
                top += block.height
            labels.append(svg_text(group.heading, RIGHT_TEXT_X, group.heading_y, RIGHT_LABEL_W))
            next_class = class_top
            for entry in group.entries:
                ribbon_width = entry.cents * self.scale
                right_top = entry.center - ribbon_width / 2
                ribbons.append(ribbon(class_id, entry.identifier, entry.cents, self.scale, COLOURS[kind],
                                      CLASS_X + CLASS_W, next_class, RIGHT_X, RIGHT_X, right_top))
                next_class += ribbon_width
                gathered = entry.amount is None
                fill = f'url(#hatch-{kind})' if gathered else COLOURS[kind]
                nodes.append(node(entry.identifier, RIGHT_X, right_top, RIGHT_W, entry.cents, fill,
                                  entry.members, '' if gathered else entry.members[0].key))
                top = entry.center - entry.body_height / 2
                text_width = RIGHT_LABEL_W if gathered else RIGHT_LABEL_W - amount_width - AMOUNT_GAP
                labels.append(svg_text(entry.name, RIGHT_TEXT_X, top, text_width))
                if entry.amount:
                    labels.append(svg_text(entry.amount, RIGHT_TEXT_X + RIGHT_LABEL_W - amount_width,
                                           top, amount_width, 'right'))
                labels.append(svg_text(entry.details, RIGHT_TEXT_X + entry.details_x,
                                       top + entry.details_y, text_width - entry.details_x))

        return (f'<section class="box" {box_attributes("flow", MARGIN, y, BOX_WIDTH, height)}>'
                f'<svg width="{BOX_WIDTH}" height="{px(height)}" viewBox="0 0 {BOX_WIDTH} {px(height)}" '
                f'xmlns="http://www.w3.org/2000/svg" aria-label="Grant flows from the foundation to recipients">'
                f'<defs>{"".join(patterns)}</defs>{"".join(ribbons)}{"".join(nodes)}{"".join(labels)}'
                '</svg></section>')

    def page(self, css, minimum, maximum):
        header, chart_y = self.header()
        years = ''
        if 'years_caption' in self.copy:
            years, years_height = self.draw_years(chart_y)
            chart_y += years_height + 14
        table_plan = self.prepare_table() if self.copy.get('table_title', '').strip() else None
        table_space = 18 + table_plan[-1] if table_plan else 0
        notes, foot, foot_height = self.prepare_footer()
        remaining = TARGET_HEIGHT - chart_y - table_space - foot_height
        groups, chart_height, amount_width = self.choose_chart(remaining, minimum, maximum)
        chart = self.draw_chart(chart_y, groups, chart_height, amount_width)
        chart_bottom = chart_y + chart_height
        table = self.draw_table(chart_bottom + 18, *table_plan) if table_plan else ''
        foot_y = chart_bottom + table_space
        page_height = foot_y + foot_height
        page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<title>Gates Foundation grants to media organisations</title>'
                f'<style>{css}</style></head><body><main class="page" '
                f'{box_attributes("page", 0, 0, PAGE_WIDTH, page_height)}>'
                f'{header}{years}{chart}{table}{self.footer(foot_y, notes, foot)}</main></body></html>\n')
        return page, page_height, sum(not entry.identifier.startswith('more.') for group in groups
                                      for entry in group.entries)


def ribbon(source, target, cents, scale, color, x0, y0, curve_end, x1, y1):
    width = cents * scale
    a = x0 + (curve_end - x0) * .40
    b = curve_end - (curve_end - x0) * .40
    d = (f'M {px(x0)} {px(y0)} C {px(a)} {px(y0)} {px(b)} {px(y1)} {px(curve_end)} {px(y1)} '
         f'H {px(x1)} V {px(y1 + width)} H {px(curve_end)} C {px(b)} {px(y1 + width)} '
         f'{px(a)} {px(y0 + width)} {px(x0)} {px(y0 + width)} Z')
    return (f'<path data-from="{source}" data-to="{target}" data-cents="{cents}" '
            f'd="{d}" fill="{color}" fill-opacity=".45"/>')


def write_tsv(out, name, fields, rows):
    with (out / name).open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def write_text(out, name, value):
    with (out / name).open('x', encoding='utf-8', newline='') as stream:
        stream.write(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--table', type=Path, required=True)
    parser.add_argument('--copy', type=Path, required=True)
    parser.add_argument('--facts', type=Path)
    parser.add_argument('--label-min', type=parse_cents, metavar='DOLLARS')
    parser.add_argument('--max-labelled', type=int, metavar='N')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.max_labelled is not None and args.max_labelled < 0:
        parser.error('--max-labelled must be non-negative')
    try:
        if os.path.lexists(args.out):
            raise FileExistsError(f'output already exists: {args.out}')
        rows = read_grants(args.table)
        brands = aggregate(rows)
        copy = read_copy(args.copy)
        external = read_external(args.facts)
        css, fonts = font_faces(HERE / 'input/card_style.css')
        css += '\n' + (HERE / 'flow.css').read_text(encoding='utf-8')
        figure = Figure(rows, brands, copy, external, fonts)
        html, height, count = figure.page(css, args.label_min, args.max_labelled)

        args.out.mkdir()
        html_path = 'gates-media-flow.html'
        write_text(args.out, html_path, html)
        relative_out = Path(os.path.relpath(args.out, Path.cwd()))
        jobs = [{'html': (relative_out / html_path).as_posix(),
                 'png': (relative_out / 'gates-media-flow.png').as_posix(),
                 'width': PAGE_WIDTH, 'height': None, 'scale': 2}]
        write_text(args.out, 'jobs.json', json.dumps(jobs, indent=2) + '\n')
        write_tsv(args.out, 'numbers.tsv', NUMBER_FIELDS,
                  ((key, *figure.facts.values[key]) for key in sorted(figure.canvas.fact_ids)))
        write_tsv(args.out, 'text.tsv', ('element', 'text'), figure.canvas.text.items())
        write_tsv(args.out, 'geometry.tsv', GEOMETRY_FIELDS, figure.canvas.geometry)
        print(f'Built {len(rows)} grants, {len(brands)} brands, {count} labelled, '
              f'{PAGE_WIDTH} × {height:.1f} CSS px: {args.out}')
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(1, f'build: {exc}\n')


if __name__ == '__main__':
    main()
