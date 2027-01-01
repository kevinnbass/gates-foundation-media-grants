#!/usr/bin/env python3
"""Draws CARD.png (cases by year, from sources/) and CARD_2.png (two passages of the board's minutes). Python 3 and Pillow."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, YEARS, BEFORE, AFTER
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, GREY, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897f', '#f3d9a4'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s): s.i = Image.new('RGB', (W, 3750), PAPER); s.d = ImageDraw.Draw(s.i); s.boxes = []
    def t(s, x, y, txt, size, col=INK, wt=400, a='la', k='i'):
        f = font(k, size, wt); s.d.text((x, y), txt, font=f, fill=col, anchor=a); b = s.d.textbbox((x, y), txt, font=f, anchor=a)
        assert b[0] >= 40 and b[2] <= W - 40 and b[3] <= 3750, ('runs out', txt, b)
        for q, n in s.boxes: assert b[2] <= q[0] or b[0] >= q[2] or b[3] <= q[1] or b[1] >= q[3], ('covers', txt, n)
        s.boxes.append((b, txt)); return b
    def head(s, kick, title, top=232):
        s.t(L, 85, kick.upper(), 72, MUTE, 600); s.d.rectangle([L, 185, R, 188], fill=LINE); y = 225; z = top
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
        for l in title: s.t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.02)
        return y + 40
    def foot(s, y, src):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 30
        for l in src: s.t(L, y, l, 70, MUTE); y += 84
        s.i = s.i.crop((0, 0, W, y + 30))
    def passage(s, x, y, text, marked, size, right):
        """one passage of a paper, set word by word; the words of each marked phrase get a marker behind them"""
        words = text.split(' '); hot = set()
        for m in marked:
            q = m.split(' '); i = next(i for i in range(len(words)) if words[i:i + len(q)] == q); hot |= set(range(i, i + len(q)))
        f = font('n', size, 450); sp = s.d.textlength(' ', font=f); rows = [[]]; cx = x
        for i, w in enumerate(words):
            n = s.d.textlength(w, font=f)
            if cx + n > right: rows.append([]); cx = x
            rows[-1].append((i, w, cx, n)); cx += n + sp
        h = int(size * 1.3)
        for row in rows:
            for i, w, a, n in row:
                if i in hot: s.d.rectangle([a - 10, y - size * .02, a + n + (sp + 10 if i + 1 in hot and (i, w, a, n) != row[-1] else 10), y + size * 1.06], fill=MARK)
            for i, w, a, n in row: s.d.text((a, y), w, font=f, fill=INK)
            y += h
        return y
    def save(s, n): assert s.i.height <= 1.25 * W, s.i.height; s.i.save(f'{ROOT}/{n}', optimize=True); print(n, s.i.size)
def card1():
    c = Card(); y = c.head('The world, May 2010 to April 2024', ['WHO pulled one strain', 'from the polio vaccine.', 'Paralysis cases exploded.'], 226)
    c.t(L, y, 'Polio cases from mutated forms of that strain,', 84, INK2); c.t(L, y + 104, 'by year, May to April', 84, INK2); y += 215
    base = y + 1560; step = (R - L) / len(YEARS); bw = step * .76; top = max(v[2] for v in YEARS); H = 1330
    sx = L + step * len(BEFORE) - (step - bw) / 2
    for i, (a, b, n, _, _) in enumerate(YEARS):
        x = L + i * step; h = n / top * H; after = a >= '2016-05'
        c.d.rectangle([x, base - h, x + bw, base], fill=ACC if after else GREY)
        c.t(x + bw / 2, base - h - 18, f'{n:,}', 84, ACCT if after else INK2, 700, 'mb')
        if i in (0, 2, 4, 6, 8, 10, 12): c.t(x + bw / 2, base + 30, a[:4], 72, MUTE, 400, 'ma')
    c.d.rectangle([L, base, R, base + 5], fill=INK)
    c.d.rectangle([sx - 4, base - 1040, sx + 4, base], fill=INK)
    c.t(sx - 34, base - 1040, 'April 2016:', 92, INK, 700, 'ra'); c.t(sx - 34, base - 930, 'the strain is pulled', 92, INK, 700, 'ra'); c.t(sx - 34, base - 800, 'WHO and its partners,', 76, INK2, 400, 'ra'); c.t(sx - 34, base - 705, '155 countries and territories', 76, INK2, 400, 'ra')
    c.foot(base + 150, ['Each bar starts in May of its year. Count of May 15, 2024. Not in the bars: the old', 'drops also paralyzed about 200 to 400 children a year directly, all strains together.', 'Source: evaluation for the Global Polio Eradication Initiative, September 30, 2024.']); c.save('CARD.png')
def card2():
    c = Card(); y = c.head("The polio program's board, minutes", ['The board knew the backup', 'shots were missing.', 'The date stayed.'], 226); y += 10
    def block(day, who, text, marked):
        nonlocal y
        c.d.rectangle([L, y, R, y + 3], fill=LINE); y += 40; c.t(L, y, day, 92, ACCT, 700); y += 118; c.t(L, y, who, 76, INK2); y += 125
        y = c.passage(L + 60, y, text, marked, 128, R); y += 55
    block('September 25, 2015', "What the Gates Foundation's board member noted", '... increasing IPV supply before the switch is unlikely, but other alternatives should be considered.', ['before the switch is unlikely,'])
    block('September 25, 2015', "The chair's summary", '... advocate that OPV switch occurs in April 2016 despite delays in IPV introduction as recommended by the SAGE working group ...', ['despite delays in IPV introduction'])
    block('April 12, 2016, five days before the start', "The board's decision", 'IPV supply to approximately 45 Tier 3 and 4 countries is suspended until Q4/2017 ...', ['approximately 45', 'is suspended'])
    c.foot(y, ['IPV: the backup shot. OPV: the vaccine drops. Tier 3 and 4: rated as lower risk.', "SAGE: WHO's advisory group of vaccine experts.", 'Source: Polio Oversight Board, minutes, pages 6 and 9, and page 3.']); c.save('CARD_2.png')
card1(); card2()
