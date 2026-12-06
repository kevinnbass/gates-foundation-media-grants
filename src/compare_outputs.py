"""Compare the page and layout without rounding the values printed on it."""

from decimal import Decimal
from html.parser import HTMLParser
import re

from tables import read_tsv

TOLERANCE = Decimal('0.01')
NUMERIC_GEOMETRY = {'x', 'y', 'x1', 'y1', 'x2', 'y2', 'width', 'height', 'viewbox', 'd',
                    'data-x', 'data-y', 'data-w', 'data-h'}
GEOMETRY_STYLE = re.compile(r'(?<![\w-])(?:left|top|width|height):[^;]+')
NUMBER = re.compile(r'-?\d+(?:\.\d+)?')


def close(left, right):
    a, b = Decimal(left), Decimal(right)
    return a.is_finite() and b.is_finite() and abs(a - b) <= TOLERANCE


def geometry(left, right):
    coordinates = ('x', 'y', 'width', 'height', 'min_height')
    a, b = read_tsv(left), read_tsv(right)
    return len(a) == len(b) and all(
        x.keys() == y.keys() and
        all(close(x[key], y[key]) if key in coordinates else x[key] == y[key] for key in y)
        for x, y in zip(a, b)
    )


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.events = []
        self.feed(source)
        self.close()

    def start(self, kind, tag, attrs):
        self.events.append((kind, tag, attrs))

    def handle_starttag(self, tag, attrs):
        self.start('start', tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self.start('empty', tag, attrs)

    def handle_endtag(self, tag):
        self.events.append(('end', tag, []))

    def handle_data(self, data):
        self.events.append(('data', data, []))

    def handle_entityref(self, name):
        self.events.append(('entity', name, []))

    def handle_charref(self, name):
        self.events.append(('character', name, []))

    def handle_decl(self, declaration):
        self.events.append(('declaration', declaration, []))


def compare_numeric_fragments(left, right):
    a, b = NUMBER.findall(left), NUMBER.findall(right)
    return NUMBER.sub('#', left) == NUMBER.sub('#', right) and all(close(x, y) for x, y in zip(a, b))


def attribute(key, left, right):
    if left == right:
        return True
    if left is None or right is None:
        return False
    if key in NUMERIC_GEOMETRY:
        return compare_numeric_fragments(left, right)
    if key == 'style':
        a, b = GEOMETRY_STYLE.findall(left), GEOMETRY_STYLE.findall(right)
        return (GEOMETRY_STYLE.sub('#', left) == GEOMETRY_STYLE.sub('#', right)
                and all(compare_numeric_fragments(x, y) for x, y in zip(a, b)))
    return False


def html(left, right):
    a, b = left.read_bytes(), right.read_bytes()
    if a == b:
        return True
    a, b = (Page(data.decode('utf-8')).events for data in (a, b))
    return len(a) == len(b) and all(
        kind == other_kind and tag == other_tag and len(attrs) == len(other_attrs) and
        all(key == other_key and attribute(key, value, other_value)
            for (key, value), (other_key, other_value) in zip(attrs, other_attrs))
        for (kind, tag, attrs), (other_kind, other_tag, other_attrs) in zip(a, b)
    )
