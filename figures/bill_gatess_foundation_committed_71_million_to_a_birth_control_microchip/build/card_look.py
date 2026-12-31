"""Paper, type and column of the second and the third card. A card is 2000 pixels wide and as tall as its words need."""
import functools
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUTED, LINE, ORANGE, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, M, CW = 2000, 90, 1820


@functools.lru_cache(64)
def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font('inter.woff2', size, min(32, max(14, size)), weight)


def serif(size, weight=650):
    return font('newsreader.woff2', size, weight, 72)


def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur+' '+w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out+[cur]


def even(text, f, width):
    """as few lines as fit, and those as even as they get"""
    best = wrap(text, f, width)
    low, high = width*.5, width
    if len(best) > 1:
        for _ in range(10):
            mid = (low+high)/2
            q = wrap(text, f, mid)
            if len(q) <= len(best) and max(f.getlength(s) for s in q) <= mid:
                high, best = mid, q
            else:
                low = mid
    return best


class Card:
    def __init__(self):
        self.im = Image.new('RGB', (W, 4000), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.y = 78

    def text(self, t, f, fill=INK, lh=1.25):
        for s in even(t, f, CW):
            self.d.text((M, self.y), s, font=f, fill=fill)
            self.y += round(f.size*lh)

    def rule(self):
        self.d.rectangle([M, self.y, W-M, self.y+3], fill=LINE)
        self.y += 4

    def done(self):
        return self.im.crop((0, 0, W, self.y+66))


def save(im):
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit('one argument: the picture to write, OUT.png')
    im.save(sys.argv[1])


def pictures(im, v):
    """the card and its previews, as build/count.py asks for them"""
    yield f'CARD__v{v}.png', im
    for w in (390, 1000):
        yield f'preview{w}__v{v}.png', im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
