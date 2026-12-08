"""The text of every element marked data-el in a page the figure builders write, read without a browser.

The text of an element is its textContent with runs of white space made single spaces (as the builders' elements tables give it).
Usage as a module: elements(html) -> list of (element id, text) in page order."""
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.open, self.order = [], [], []
        self.text = {}

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        el = dict(attrs).get('data-el')
        self.stack.append(el)
        if el is not None:
            self.order.append(el)
            self.text[el] = self.text.get(el, '') if el in self.text else ''

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        self.stack.pop()

    def handle_data(self, data):
        for el in self.stack:
            if el is not None:
                self.text[el] += data


def elements(html):
    p = _P()
    p.feed(html)
    p.close()
    seen, out = set(), []
    for el in p.order:
        if el not in seen:
            seen.add(el)
            out.append((el, ' '.join(p.text[el].split())))
    return out
