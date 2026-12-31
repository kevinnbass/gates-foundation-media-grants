"""python3 build/draw_card.py : draws CARD.png (3000 pixels wide), CARD_1000.png and CARD_390.png from tables/all_52.tsv and the short names in count.py: all 52 bodies, one tile each."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import count as C
W, L, R = 3000, 90, 2910
PAPER, INK, SEC, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#a39d8f', '#9a3e20'
def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f
T = {int(r[0]): r for r in C.read('all_52.tsv')}
im = Image.new('RGB', (W, 3800), PAPER); g = ImageDraw.Draw(im)
y = 60
def line(parts, f, lead):
    global y
    y += lead; x = L
    for s, c in parts:
        g.text((x, y), s, font=f, fill=c, anchor='ls'); x += f.getlength(s)
    assert x <= R, x
f = font(186, 650, True)
line([('Of 52 bodies that could judge', INK)], f, 190)
line([('Bill Gates, ', INK), ('34 had his grants', RUST)], f, 190)
y += 96
CW, GAP, TH, STEP = 910, 45, 116, 129
def tile(x, yy, w, s, mark, size=72):
    b = (x, yy, x+w, yy+TH)
    if mark == 'grant': g.rectangle(b, fill=RUST)
    elif mark == 'none': g.rectangle(b, fill='white', outline=RULE, width=5)
    else:
        g.rectangle(b, fill='#ecd9cf', outline=RUST, width=5)
    n = size
    while font(n, 600).getlength(s) > w-44: n -= 1
    assert n >= 66, (s, n)
    g.text((x+24, yy+TH/2), s, font=font(n, 600), fill='white' if mark == 'grant' else INK, anchor='lm')
# legend with the sums
m = {k: sum(r[3] == k for r in T.values()) for k in ('grant', 'none', 'unclear')}
for i, (k, s) in enumerate((('grant', f"{m['grant']} have had a grant"), ('none', f"{m['none']} have none"), ('unclear', f"{m['unclear']} only via the parent"))):
    tile(L+i*(CW+GAP), y, CW, s, k, 84)
y += TH+44
g.line((L, y, R, y), fill=RULE, width=4)
y += 6
heads = ['Health and schools', 'Think tanks', 'Charity raters', 'Aid evaluators', 'News and fact checks', 'Journals and publishers', 'By law']
cols = [[0], [1, 2, 3], [4, 5, 6]]
end = y
for i, gs in enumerate(cols):
    x, yy = L+i*(CW+GAP), y
    for k in gs:
        v = [j for j in C.J if j[1] == k]
        have = sum(T[j[0]][3] == 'grant' for j in v)
        nf, hf = font(80, 650, True), font(54, 620)
        num = f'{have} of {len(v)}'
        yy += 112
        h = heads[k]
        g.text((x, yy), h, font=hf, fill=INK, anchor='ls')
        assert hf.getlength(h)+nf.getlength(num) < CW-20, h
        g.text((x+CW, yy), num, font=nf, fill=RUST, anchor='rs')
        yy += 24
        for j in v:
            tile(x, yy, CW, j[3], T[j[0]][3]); yy += STEP
        yy += 8
    end = max(end, yy)
y = end+4
ff = font(46, 500)
for s in ('Gates Foundation, list of committed grants, Dec. 15, 2026. Our list of bodies, by a rule on the page. Johns Hopkins to Michigan:', 'schools of public health. Seven of the 34 have it via a university, parent or publisher. New York Times: one grant, to its charity.'):
    line([(s, SEC)], ff, 60)
y += 60
im = im.crop((0, 0, W, round(y)))
out = HERE.parent
im.save(out/'CARD.png')
for w in (1000, 390): im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(out/f'CARD_{w}.png')
print(im.size, round(im.height/W, 2))
