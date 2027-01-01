#!/usr/bin/env python3
"""Draws one extra card of this page: passages of the source with the key words marked (Python 3 and Pillow).

    python3 -IB build/paper_card.py NAME      reads build/paper_card__NAME.json, writes CARD_NAME.png beside the page

A passage is either set in our type (words and order as the source prints them) or a strip cut out of the print of an email."""
import json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
PAPER, INK, INK2, MUTE, LINE, ACCT, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#f6cdb9'
W, L, R = 3000, 135, 2865
def font(kind, size, wt):
    f = ImageFont.truetype(str(HERE / 'fonts' / (('newsreader' if kind == 'n' else 'inter') + '.woff2')), size)
    f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
def main(name):
    c = json.loads((HERE / f'paper_card__{name}.json').read_text(encoding='utf-8'))
    im = Image.new('RGB', (W, 4200), PAPER); d = ImageDraw.Draw(im); y = 95
    def wrap(t, f, w):
        out = ['']
        for x in t.split(' '):
            if out[-1] and d.textlength(out[-1] + ' ' + x, font=f) > w: out.append(x)
            else: out[-1] = (out[-1] + ' ' + x).strip()
        return out
    def put(t, size, col, wt, kind='i', gap=1.25):
        nonlocal y
        f = font(kind, size, wt)
        for l in wrap(t, f, R - L): d.text((L, y), l, font=f, fill=col); y += int(size * gap)
    put(c['kicker'], 74, MUTE, 600); y += 20; d.rectangle([L, y, R, y + 3], fill=LINE); y += 45
    put(c['title'], c.get('title_size', 225), INK, 650, 'n', 1.05); y += 35
    if c.get('big'): put(c['big'], 400, ACCT, 650, 'n', 1.1); y += 25
    if c.get('sub'): put(c['sub'], 96, INK2, 400); y += 35
    for p in c['passages']:
        put(p['label'], 92, INK, 650); y += 18
        if 'strip' in p:
            s = Image.open(HERE / 'strips' / p['strip']).convert('RGB'); k = min((R - L - 120) / s.width, p.get('scale', 2.6)); box = [round(v * k) for v in p['mark']]
            s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS); m = Image.new('RGB', s.size, 'white'); ImageDraw.Draw(m).rectangle(box, fill=MARK)
            s = ImageChops.multiply(s, m); h = s.height + 90; d.rectangle([L, y, R, y + h], fill='white', outline=LINE, width=4); im.paste(s, (L + 55, y + 45)); y += h + 50; continue
        f = font('n', p.get('size', 128), 430); lh = int(p.get('size', 128) * 1.3); ls = wrap(p['words'], f, R - L - 130); h = lh * len(ls) + 90
        d.rectangle([L, y, R, y + h], fill='white', outline=LINE, width=4); at = 0; spans = []
        for m in p['marked']: assert p['words'].count(m) == 1, m; i = p['words'].index(m); spans.append((i, i + len(m)))
        for n, l in enumerate(ls):
            yy = y + 62 + n * lh
            for a, b in spans:
                a, b = max(a, at), min(b, at + len(l))
                if a < b:
                    x0 = L + 65 + d.textlength(l[:a - at], font=f); x1 = L + 65 + d.textlength(l[:b - at], font=f); d.rectangle([x0 - 10, yy - 8, x1 + 10, yy + lh - 26], fill=MARK)
            d.text((L + 65, yy), l, font=f, fill=INK); at += len(l) + 1
        y += h + 55
    y += 10; d.rectangle([L, y, R, y + 3], fill=LINE); y += 35
    for t in c['foot']: put(t, 72, MUTE, 400)
    y += 60; assert y <= 1.3 * W, y
    im.crop((0, 0, W, y)).save(HERE.parent / f'CARD_{name}.png', optimize=True); print(name, W, y)
main(sys.argv[1])
