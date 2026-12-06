"""Measure glyph advances and lay out text using only the Python standard library."""

from base64 import b64encode
from dataclasses import dataclass, replace
from functools import lru_cache
import re
from pathlib import Path
from struct import unpack_from
import unicodedata

from grants import Run

FONT_FACE = re.compile(
    r"@font-face\{font-family:'([^']+)';font-weight:(\d+);font-style:normal;"
    r"src:url\('([^']+)'\);\}")


def font_faces(path):
    style = path.read_text(encoding='utf-8')
    matches = list(FONT_FACE.finditer(style))
    paths = {(m[1], int(m[2])): path.parent / m[3] for m in matches}
    required = {(family, weight) for family in ('Inter', 'Noto Serif') for weight in (400, 700)}
    if not required <= paths.keys():
        raise ValueError(f'{path}: missing card font declarations')
    css = []
    for match in matches:
        font = paths[match[1], int(match[2])]
        kind = 'otf' if font.suffix == '.otf' else 'ttf'
        data = b64encode(font.read_bytes()).decode('ascii')
        css.append(match[0].replace(match[3], f'data:font/{kind};base64,{data}'))
    return ''.join(css), paths


def u16(data, at):
    return unpack_from('>H', data, at)[0]


def u32(data, at):
    return unpack_from('>I', data, at)[0]


class Font:
    """OpenType hmtx advances through Unicode cmap formats 4 and 12."""

    def __init__(self, path):
        data = path.read_bytes()
        tables = dict(
            (tag, data[offset:offset + length])
            for tag, _, offset, length in
            (unpack_from('>4sIII', data, 12 + 16 * i) for i in range(u16(data, 4))))
        self.units = u16(tables[b'head'], 18)
        self.hmtx = tables[b'hmtx']
        self.long_metrics = u16(tables[b'hhea'], 34)
        cmap = tables[b'cmap']
        subtables = {}
        for i in range(u16(cmap, 2)):
            platform, encoding, offset = unpack_from('>HHI', cmap, 4 + 8 * i)
            if platform == 0 or (platform == 3 and encoding in (1, 10)):
                kind = u16(cmap, offset)
                if kind in (4, 12):
                    subtables[kind] = cmap[offset:]
        self.cmap4 = subtables.get(4)
        self.groups = []
        if 12 in subtables:
            table = subtables[12]
            self.groups = [unpack_from('>III', table, 16 + 12 * i) for i in range(u32(table, 12))]
        if not self.cmap4 and not self.groups:
            raise ValueError(f'{path}: no supported Unicode character table')
        self.digit = max(self.advance(self.glyph(ord(digit))) for digit in '0123456789')

    def glyph(self, code):
        low, high = 0, len(self.groups)
        while low < high:
            mid = (low + high) // 2
            start, end, first = self.groups[mid]
            if code < start:
                high = mid
            elif code > end:
                low = mid + 1
            else:
                return first + code - start
        table = self.cmap4
        if not table or code > 65535:
            return 0
        count = u16(table, 6) // 2
        low, high = 0, count
        while low < high:
            mid = (low + high) // 2
            if u16(table, 14 + 2 * mid) < code:
                low = mid + 1
            else:
                high = mid
        i = low
        if i == count or code < u16(table, 16 + 2 * (count + i)):
            return 0
        delta = u16(table, 16 + 2 * (2 * count + i))
        position = 16 + 2 * (3 * count + i)
        distance = u16(table, position)
        if not distance:
            return (code + delta) % 65536
        start = u16(table, 16 + 2 * (count + i))
        glyph = u16(table, position + distance + 2 * (code - start))
        return (glyph + delta) % 65536 if glyph else 0

    def advance(self, glyph):
        return u16(self.hmtx, 4 * min(glyph, self.long_metrics - 1)) / self.units

    @lru_cache(maxsize=4096)
    def width(self, char):
        if char == '\t':
            return 4 * self.advance(self.glyph(ord(' ')))
        if char in '\r\n' or unicodedata.category(char) in ('Mn', 'Me', 'Cf'):
            return 0
        if char in '0123456789':
            return self.digit
        glyph = self.glyph(ord(char))
        return self.advance(glyph) if glyph else 1.5


@dataclass(frozen=True)
class Style:
    size: int
    leading: int
    weight: int = 400
    family: str = 'Inter'
    caps: bool = False
    ink: str = ''

    def css(self):
        transform = 'text-transform:uppercase;' if self.caps else ''
        fallback = 'Georgia,serif' if self.family == 'Noto Serif' else 'system-ui,sans-serif'
        return (f"font-family:'{self.family}',{fallback};font-size:{self.size}px;"
                f"font-weight:{self.weight};line-height:{self.leading}px;{transform}")


@dataclass(frozen=True)
class Line:
    runs: tuple
    separator: tuple
    width: float

    @property
    def text(self):
        return ''.join(run.text for run in (*self.runs, *self.separator))


@dataclass(frozen=True)
class Block:
    element: str
    lines: tuple
    style: Style

    @property
    def height(self):
        return len(self.lines) * self.style.leading

    @property
    def text(self):
        return ''.join(line.text for line in self.lines)


class Typesetter:
    def __init__(self, paths):
        self.fonts = {(family, weight): Font(paths[family, weight])
                      for family in ('Inter', 'Noto Serif') for weight in (400, 700)}

    def width(self, run, style):
        font = self.fonts[style.family, 700 if run.bold else style.weight]
        text = run.text.upper() if style.caps else run.text
        return sum(font.width(char) for char in text) * style.size * 1.05

    def block(self, element, runs, style, width):
        # Hold spaces at a line break out of the visible line, but retain them in the DOM.
        tokens = []
        word = []
        for run in runs:
            pieces = [run] if run.fact else [
                replace(run, text=part) for part in re.findall(r'\s+|\S+', run.text)]
            for part in pieces:
                if not part.fact and part.text.isspace():
                    if word:
                        tokens.append((False, word))
                        word = []
                    tokens.append((True, [part]))
                else:
                    word.append(part)
        if word:
            tokens.append((False, word))

        lines = []
        current = []
        pending = []
        length = 0.0
        limit = width - 2

        def finish():
            nonlocal current, pending, length
            if current or pending:
                lines.append(Line(tuple(current), tuple(pending), length + 2 if current else 0))
            current, pending, length = [], [], 0.0

        for space, parts in tokens:
            if space:
                pending.extend(parts)
                continue
            word_width = sum(self.width(run, style) for run in parts)
            space_width = sum(self.width(run, style) for run in pending)
            if (any('\n' in run.text or '\r' in run.text for run in pending)
                    or length + space_width + word_width > limit):
                finish()
                space_width = 0
            if word_width <= limit:
                current.extend(pending + parts)
                pending = []
                length += space_width + word_width
                continue
            # A long unbroken name can wrap at a character. Each annotated fact stays intact.
            for part in parts:
                fragments = [part] if part.fact else [replace(part, text=char) for char in part.text]
                for fragment in fragments:
                    advance = self.width(fragment, style)
                    if advance > limit:
                        raise ValueError(f'{element}: annotated value is wider than its column')
                    if length + advance > limit:
                        finish()
                    current.append(fragment)
                    length += advance
        finish()
        return Block(element, tuple(lines), style)
