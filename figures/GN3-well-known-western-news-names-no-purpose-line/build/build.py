#!/usr/bin/env python3
"""Draws figure.png (3000 by 3000) from record.tsv and build/strings.tsv only, with Pillow and the fonts in build/fonts/ (no
browser). Writes elements.tsv (every string and mark drawn, with the record rows it rests on) and render_log.tsv (what the draw
calls put on the canvas: each text with its box and font size, each bar with its rectangle and length).
Usage: python3 -I -B build/build.py --record FILE --outdir DIR   (refuses files that exist; removes nothing)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the scripts run with -I, which leaves their own folder off the path
from PIL import Image, ImageDraw, ImageFont
from common import read_tsv, write_tsv, usd, years

HERE = Path(__file__).resolve().parent
a = sys.argv[1:]
if len(a) != 4 or a[0::2] != ['--record', '--outdir']:
    sys.exit('usage: python3 -I -B build/build.py --record FILE --outdir DIR')
REC, OUT = Path(a[1]), Path(a[3])
OUT.mkdir(parents=True, exist_ok=True)
V = {r['id']: r['value'] for r in read_tsv(REC)}
S = {r['key']: r['string'] for r in read_tsv(HERE / 'strings.tsv')}

W = H = 3000
M = 130
PAPER, INK, GRAY, RULE, PANEL, BAR, TRACK = '#FBFAF7', '#161616', '#4D4D4D', '#C9C4BC', '#EEEBE4', '#2F5D8A', '#ECE9E3'
FD = str(HERE / 'fonts') + '/'
_fc = {}


def font(kind, size):
    if (kind, size) not in _fc:
        _fc[kind, size] = ImageFont.truetype(FD + {'reg': 'Inter-Regular.otf', 'semi': 'Inter-SemiBold.otf', 'bold': 'Inter-Bold.otf'}[kind], size)
    return _fc[kind, size]


img = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(img)
elements, renders = [], []


def el(eid, kind, text, rests_on, emphasis='-'):
    elements.append({'element_id': eid, 'kind': kind, 'text': text, 'rests_on': rests_on, 'emphasis': emphasis})


def wrap(s, f, width):
    out, cur = [], ''
    for w in s.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + ([cur] if cur else [])


def text(eid, x, y, s, kind, size, width, fill=INK, lh=1.22, draw=True, right=False):
    f = font(kind, size)
    lines = wrap(s, f, width)
    step = round(size * lh)
    x0, x1 = x, x
    for i, ln in enumerate(lines):
        tl = d.textlength(ln, font=f)
        xx = x - tl if right else x
        if draw:
            d.text((xx, y + i * step), ln, font=f, fill=fill)
        x0, x1 = min(x0, xx), max(x1, xx + tl)
    y1 = y + len(lines) * step
    if draw:
        renders.append({'element_id': eid, 'kind': 'text', 'text': s, 'x0': round(x0), 'y0': y, 'x1': round(x1), 'y1': y1,
                        'font_size': size, 'fill': fill, 'detail': f'lines={len(lines)}'})
    return y1


TW = W - 2 * M
for k, rid in (('gn1_foot2', 'TOTAL_19'), ('gn1_foot2', 'NEWS_TOTAL')):
    if usd(V[rid]) not in S[k]:
        sys.exit(f'the fixed string {k} does not hold the record\'s {rid}')
for k, rid in (('gn3_headline', 'ROWS'), ('gn3_sub', 'GRANTS_19'), ('gn3_sub', 'FIRST_19'), ('gn3_sub', 'LAST_19'), ('gn1_foot2', 'NEWS_N'), ('gn1_foot2', 'NEWS_GRANTS'), ('gn1_foot2', 'SHARE_PCT')):
    if V[rid] not in S[k]:
        sys.exit(f'the fixed string {k} does not hold the record\'s {rid}')
rows = [(f'R{k:02d}') for k in range(1, int(V['ROWS']) + 1)]
if sum(int(V[r + '.TOTAL']) for r in rows) != int(V['TOTAL_19']):
    sys.exit('the total of the record is not the sum of its 19 rows')
BIG = S['gn3_big_number']     # the one large number: a fixed string, which must be the total of the 19 rows
if BIG != usd(V['TOTAL_19']):
    sys.exit('the large number is not the total of the 19 rows')
BIG_SIZE = 280               # its type, px on the 3000 canvas
MIN_BAR = 560                # the longest bar may not be shorter than this, px (the row type is the largest that keeps it)


def layout(SR, draw, STEPF=136):
    """Lays the card out with row type of size SR; returns the bottom of the foot."""
    # no band and no purpose line: the total of the 19 rows, large, then the headline and the line under it
    y = 40
    y = text('S.total', M - 12, y, BIG, 'bold', BIG_SIZE, TW, lh=1.12, draw=draw)
    y = text('S.headline', M, y + 4, S['gn3_headline'], 'bold', 96, TW, draw=draw)
    y = text('S.sub', M, y + 14, S['gn3_sub'], 'reg', 50, TW, GRAY, draw=draw)
    # the rows
    y += 56
    SN = round(SR * 0.85)
    lw = max(d.textlength(V[r + '.LABEL'], font=font('semi', SR)) for r in rows)
    sw = max(d.textlength(usd(V[r + '.TOTAL']), font=font('bold', SR)) for r in rows)
    nw = max(d.textlength(years(V[r + '.FIRST'], V[r + '.LAST'], V[r + '.GRANTS']), font=font('reg', SN)) for r in rows)
    BX = round(M + lw + 36)
    NX = W - M - nw
    BWMAX = NX - 40 - sw - 24 - BX
    BARW[0] = BWMAX
    top_val = max(int(V[r + '.TOTAL']) for r in rows)
    step = round(SR * STEPF / 100)
    bh = round(SR * 0.86)
    for r in rows:
        t = int(V[r + '.TOTAL'])
        L = BWMAX * t / top_val
        text(f'{r}.label', M, y, V[r + '.LABEL'], 'semi', SR, lw + 10, draw=draw)
        by = y + round((SR * 1.22 - bh) / 2)
        if draw:
            d.rectangle([BX, by, BX + L, by + bh], fill=BAR)
            renders.append({'element_id': f'{r}.bar', 'kind': 'bar', 'text': str(t), 'x0': BX, 'y0': by, 'x1': round(BX + L), 'y1': by + bh,
                            'font_size': 0, 'fill': BAR, 'detail': f'px={L:.3f}; scale {BWMAX:.3f} px for {top_val}'})
        text(f'{r}.sum', round(BX + L + 24), y, usd(t), 'bold', SR, sw + 10, draw=draw)
        text(f'{r}.note', NX, y + round((SR - SN) * 0.75), years(V[r + '.FIRST'], V[r + '.LAST'], V[r + '.GRANTS']), 'reg', SN, nw + 10, GRAY, draw=draw)
        y += step
    y += 20
    if draw:
        d.line([M, y, W - M, y], fill=RULE, width=3)
    y += 26
    for i in (1, 2, 3):
        y = text(f'S.foot{i}', M, y, S[f'gn1_foot{i}'], 'reg', 36, TW, GRAY, draw=draw) + 12
    return y


BARW = [0]
SR = None
for size in range(120, 39, -1):
    if layout(size, False) <= H - 70 and BARW[0] >= MIN_BAR:
        SR = size
        break
if SR is None:
    sys.exit('the rows do not fit the page')
# the row type set, the rows take the height that is left: the widest spacing (1.36 to 1.60 of the type) that still fits
STEPF = max(f for f in range(136, 161) if layout(SR, False, f) <= H - 70)
end = layout(SR, True, STEPF)
for r in rows:
    lab, t = V[r + '.LABEL'], int(V[r + '.TOTAL'])
    el(f'{r}.label', 'row', lab, f'{r}.LABEL')
    el(f'{r}.bar', 'bar', str(t), f'{r}.TOTAL;R01.TOTAL', 'length: the sum, one scale for every row')
    el(f'{r}.sum', 'sum', usd(t), f'{r}.TOTAL')
    el(f'{r}.note', 'grants and years', years(V[r + '.FIRST'], V[r + '.LAST'], V[r + '.GRANTS']), f'{r}.GRANTS;{r}.FIRST;{r}.LAST')
el('S.total', 'the one large number: the total of the 19 rows', BIG, 'TOTAL_19;' + ';'.join(r + '.TOTAL' for r in rows), 'size: the largest type of the card; the sum of the 19 rows')
el('S.headline', 'headline', S['gn3_headline'], 'ROWS')
el('S.sub', 'under the headline', S['gn3_sub'], 'GRANTS_19;FIRST_19;LAST_19')
for i in (1, 2, 3):
    el(f'S.foot{i}', 'foot', S[f'gn1_foot{i}'], 'NEWS_N;NEWS_TOTAL;NEWS_GRANTS;TOTAL_19;SHARE_PCT' if i == 2 else '-')
img.save(OUT / 'figure.png', format='PNG', optimize=False)
write_tsv(OUT / 'elements.tsv', ['element_id', 'kind', 'text', 'rests_on', 'emphasis'], elements)
write_tsv(OUT / 'render_log.tsv', ['element_id', 'kind', 'text', 'x0', 'y0', 'x1', 'y1', 'font_size', 'fill', 'detail'], renders)
print(f'figure: {W} by {H}; {len(elements)} elements; {len(renders)} draw calls logged; total {BIG_SIZE} px; row type {SR} px; row step {STEPF / 100:.2f}; longest bar {BARW[0]:.0f} px; foot ends at {end}')
