#!/usr/bin/env python3
"""Draws figure.png (3000 by 3000) from record.tsv and build/strings.tsv only, with Pillow and the fonts in build/fonts/ (no
browser). Writes elements.tsv (every string and mark drawn, with the record rows it rests on) and render_log.tsv (what the draw
calls put on the canvas: each text with its box and font size, each bar with its rectangle and length).
Usage: python3 -I -B build/build.py --record FILE --outdir DIR   (refuses files that exist; removes nothing)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the scripts run with -I, which leaves their own folder off the path
from PIL import Image, ImageDraw, ImageFont
from common import read_tsv, write_tsv, usd, years, BAND_ON_CARD, BAND_HEIGHT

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
for k, rid in (('gn1_sub', 'TOTAL_19'), ('gn1_foot2', 'TOTAL_19'), ('gn1_foot2', 'NEWS_TOTAL')):
    if usd(V[rid]) not in S[k]:
        sys.exit(f'the fixed string {k} does not hold the record\'s {rid}')
for k, rid in (('gn1_headline', 'ROWS'), ('gn1_sub', 'GRANTS_19'), ('gn1_foot2', 'NEWS_N'), ('gn1_foot2', 'NEWS_GRANTS'), ('gn1_foot2', 'SHARE_PCT')):
    if V[rid] not in S[k]:
        sys.exit(f'the fixed string {k} does not hold the record\'s {rid}')
rows = [(f'R{k:02d}') for k in range(1, int(V['ROWS']) + 1)]
BANDS = [f'B{j}' for j in range(1, len(BAND_ON_CARD) + 1)]


def attr(b):
    lab, lis = V[f'{b}.LABEL'], V[f'{b}.LISTED']
    who = lab if lis == lab else f'{lab}, listed as {lis}'
    return f'{who}: {usd(V[b + ".AMOUNT"])} committed, {V[b + ".MONTH"]}'


def layout(SR, draw):
    """Lays the card out with row type of size SR; returns the bottom of the foot."""
    y = 105
    y = text('S.headline', M, y, S['gn1_headline'], 'bold', 96, TW, draw=draw)
    y = text('S.sub', M, y + 18, S['gn1_sub'], 'reg', 50, TW, GRAY, draw=draw)
    # the top band: the foundation's own lines
    y += 40
    top = y
    if draw:
        d.rectangle([M - 30, top, W - M + 30, top + BAND_H[0]], fill=PANEL)
        renders.append({'element_id': 'S.band', 'kind': 'panel', 'text': '-', 'x0': M - 30, 'y0': top, 'x1': W - M + 30,
                        'y1': top + BAND_H[0], 'font_size': 0, 'fill': PANEL, 'detail': 'the top band'})
    # one line, whole, in the largest type (two or three lines of text) that fits the band's fixed height
    b = BANDS[0]
    q = '"' + V[f'{b}.TEXT'] + '"'
    inner = BAND_HEIGHT - 2 * 30
    for qs in range(160, 49, -1):
        n = len(wrap(q, font('semi', qs), TW - 40))
        need = round(50 * 1.22) + 26 + n * round(qs * 1.08) + 18 + round(40 * 1.22)
        if n <= 3 and need <= inner:
            break
    y0 = top + 30 + (inner - need) // 2
    y = text('S.band_title', M, y0, S['gn1_band_title_one'], 'semi', 50, TW, draw=draw)
    y = text(f'{b}.quote', M + 20, y + 26, q, 'semi', qs, TW - 40, lh=1.08, draw=draw)
    y = text(f'{b}.attr', M + 20, y + 18, attr(b), 'semi', 40, TW - 40, GRAY, draw=draw)
    QS[0] = qs
    y = top + BAND_HEIGHT
    BAND_H[0] = BAND_HEIGHT
    # the rows
    y += 46
    SN = round(SR * 0.8)
    lw = max(d.textlength(V[r + '.LABEL'], font=font('semi', SR)) for r in rows)
    sw = max(d.textlength(usd(V[r + '.TOTAL']), font=font('bold', SR)) for r in rows)
    nw = max(d.textlength(years(V[r + '.FIRST'], V[r + '.LAST'], V[r + '.GRANTS']), font=font('reg', SN)) for r in rows)
    BX = round(M + lw + 36)
    NX = W - M - nw
    BWMAX = NX - 40 - sw - 24 - BX
    top_val = max(int(V[r + '.TOTAL']) for r in rows)
    step = round(SR * 1.5)
    bh = round(SR * 0.9)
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


BAND_H = [0]
QS = [0]
SR = None
for size in range(72, 39, -1):
    if layout(size, False) <= H - 70:
        SR = size
        break
if SR is None:
    sys.exit('the rows do not fit the page')
end = layout(SR, False)
pad = (H - 70 - end)
end = layout(SR, True)
for r in rows:
    lab, t = V[r + '.LABEL'], int(V[r + '.TOTAL'])
    el(f'{r}.label', 'row', lab, f'{r}.LABEL')
    el(f'{r}.bar', 'bar', str(t), f'{r}.TOTAL;R01.TOTAL', 'length: the sum, one scale for every row')
    el(f'{r}.sum', 'sum', usd(t), f'{r}.TOTAL')
    el(f'{r}.note', 'grants and years', years(V[r + '.FIRST'], V[r + '.LAST'], V[r + '.GRANTS']), f'{r}.GRANTS;{r}.FIRST;{r}.LAST')
for b in BANDS:
    el(f'{b}.quote', 'purpose line', '"' + V[f'{b}.TEXT'] + '"', f'{b}.TEXT;{b}.ID')
    el(f'{b}.attr', 'under the line', attr(b), f'{b}.LABEL;{b}.LISTED;{b}.AMOUNT;{b}.MONTH')
el('S.headline', 'headline', S['gn1_headline'], 'ROWS')
el('S.sub', 'under the headline', S['gn1_sub'], 'TOTAL_19;GRANTS_19;FIRST_19;LAST_19')
el('S.band_title', 'title of the top band', S['gn1_band_title_one'], 'N_LINES')
for i in (1, 2, 3):
    el(f'S.foot{i}', 'foot', S[f'gn1_foot{i}'], 'NEWS_N;NEWS_TOTAL;NEWS_GRANTS;TOTAL_19;SHARE_PCT' if i == 2 else '-')
img.save(OUT / 'figure.png', format='PNG', optimize=False)
write_tsv(OUT / 'elements.tsv', ['element_id', 'kind', 'text', 'rests_on', 'emphasis'], elements)
write_tsv(OUT / 'render_log.tsv', ['element_id', 'kind', 'text', 'x0', 'y0', 'x1', 'y1', 'font_size', 'fill', 'detail'], renders)
print(f'figure: {W} by {H}; {len(elements)} elements; {len(renders)} draw calls logged; top line {QS[0]} px; row type {SR} px; foot ends at {end}')
