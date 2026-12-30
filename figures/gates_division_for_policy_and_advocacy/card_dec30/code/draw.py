"""python3 -I draw.py CARD_FOLDER OUT.png [FONTS_FOLDER]
Draws the card "Bill Gates's foundation committed five grants, $8.9 million, to educate Congress".
Every bar, every sum and every month comes from CARD_FOLDER/tables/by_year.tsv and five_grants.tsv; the sentences are typed here.
The two fonts lie in build/fonts of the page; a third argument names another folder. Needs pillow (drawn with 12.1.1).
At the end it holds the new picture against CARD.png in CARD_FOLDER."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) not in (3, 4): sys.exit(__doc__)
CARD, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FONTS = Path(sys.argv[3]) if len(sys.argv) > 3 else CARD.resolve().parent / 'build/fonts'
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, M, CW = 2000, 90, 1820
MONTHS = 'January February March April May June July August September October November December'.split()

def font(name, size, *axes): f = ImageFont.truetype(str(FONTS / name), size); f.set_variation_by_axes(list(axes)); return f
def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size, weight=650): return font('newsreader.woff2', size, weight, 72)
def table(name): return list(csv.DictReader(open(CARD / 'tables' / name, encoding='utf-8', newline=''), delimiter='\t'))

def wrap(text, f, width):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split():
            t = (cur + ' ' + w).strip()
            if f.getlength(t) <= width: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out if max(f.getlength(l) for l in out) <= width else None
def lines(text, f, width):
    """as few lines as fit, and those as even as they get"""
    L = wrap(text, f, width); lo, hi = width * .5, width
    if len(L) > 1 and '\n' not in text:
        for _ in range(10):
            mid = (lo + hi) / 2; q = wrap(text, f, mid)
            if q and len(q) <= len(L): hi = mid; L = q
            else: lo = mid
    return L

# ---------- the numbers
five = table('five_grants.tsv'); years = table('by_year.tsv'); total = sum(int(g['usd']) for g in five); rows = []
for y in years:
    g = [x for x in five if x['year'] == y['year']]; usd = int(y['usd'])
    assert len(g) == int(y['grants']) <= 1 and sum(int(x['usd']) for x in g) == usd, y
    rows.append(((MONTHS[int(g[0]['committed'][5:7]) - 1] + ' ' if g else '') + y['year'], usd))
assert len(five) == 5 and sum(v for _, v in rows) == total and {g['grantee'] for g in five} == {'The Aspen Institute Inc'}
long = next(g['months'] for g in five if g['year'] == '2016')

TOP = f'Bill Gates’s foundation\ncommitted five grants,\n${total / 1e6:.1f} million, to educate Congress'
BELOW = 'Five grants to the Aspen Institute for an “educational resource for members of Congress” on aid and developing countries, by year committed'
FOOT = (f'Subject: “development assistance”; in 2016 “U.S. interests in developing countries”. $0 means no new grant of this kind; the 2016 grant was for {long} months. '
        'Committed, not a count of what was paid out. Not counted: the foundation’s other grants that name Congress or its staff, to Aspen and to other groups. '
        'Source: the Gates Foundation’s own list of grants, updated Dec. 15, 2026.')

# ---------- the picture
im = Image.new('RGB', (W, 9000), PAPER); d = ImageDraw.Draw(im); y = 78
def text(t, f, fill, lh):
    global y
    for l in lines(t, f, CW): d.text((M, y), l, font=f, fill=fill); y += round(f.size * lh)
def rule():
    global y
    d.rectangle([M, y, W - M, y + 3], fill=LINE); y += 4
text(TOP, serif(104), INK, 1.08); y += 16; text(BELOW, inter(50), INK2, 1.3); y += 24; rule(); y += 28
BAR, STEP, LABEL = 44, 16, 48
fv = inter(LABEL + 4, 700); room = max(fv.getlength(f'${v:,}') for _, v in rows) + 30; most = max(v for _, v in rows)
for i, (name, v) in enumerate(rows):
    last = i == len(rows) - 1; text(name, inter(LABEL, 600 if last else 500), ACCT if last else INK, 1.25); w = max(4, (CW - room) * v / most); y += 4
    d.rectangle([M, y, M + w, y + BAR], fill=ACC if last else INK2); d.text((M + w + 22, y + BAR / 2), f'${v:,}', font=fv, fill=INK, anchor='lm'); y += BAR + STEP
rule(); y += 22; text(FOOT, inter(48), MUTED, 1.32); im = im.crop((0, 0, W, y + 66)); im.save(OUT)
old = CARD / 'CARD.png'
if old.exists():
    o = Image.open(old).convert('RGB'); same = o.size == im.size and o.tobytes() == im.tobytes()
    print('card: SAME, pixel by pixel' if same else 'card: DIFFERENT'); sys.exit(not same)
