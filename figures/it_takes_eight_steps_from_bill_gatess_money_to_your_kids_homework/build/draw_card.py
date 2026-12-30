"""Draws CARD.png and the previews: nine steps from top to bottom, the money and the foundation's own words at each. Every number comes from tables/."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4600, 110, 3490
PAPER, INK, SEC, MUTE, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#d9d3c5', '#b23a14'
LATER = 'national communications work around Common Core'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def short(n):
    return f'${n/1e6:.1f} million'.replace('.0 million', ' million') if n >= 1e6 else f'${n:,}'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 60, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.27):
        line = ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=font(size, w)) > width:
                t(x, y, line, size, w, c)
                line, y = '', y+size*lh
            line = (line+' '+z).strip()
        t(x, y, line, size, w, c)
        return y+size*lh

    S, A = table('the_steps'), table('all_grants_that_name_the_common_core')
    money = [int(r['dollars committed']) for r in S]
    whole = sum(int(r['dollars committed']) for r in A)
    need([int(r['step']) for r in S] == list(range(1, 10)), 'nine steps')

    later = next(r for r in A if r['grant number'] == 'OPP1157134')
    need(LATER in later["purpose in the foundation's words"] and later['month committed'] == '2016-08', 'the grant of August 2016')

    x = L
    for z in 'HOW IT WORKS':
        x += t(x, 134, z, 76, 760, RUST)+13
    t(L, 334, 'It takes eight steps from Bill Gates’s', 214, 600, serif=True, width=RR-L)
    t(L, 556, 'money to your kid’s homework.', 214, 600, RUST, serif=True)
    t(L, 668, f'The steps are {short(round(sum(money), -6))} of the {short(round(whole, -6))} in Gates Foundation grants that name the Common Core', 78, 520, SEC, width=RR-L)
    d.line((L, 712, RR, 712), fill=INK, width=5)

    top, step, xt = 712, 341, 330
    line = [top+132+step*i for i in range(8)]
    d.line((L+62, line[0]-40, L+62, line[7]-40), fill=RULE, width=8)

    def row(r, v, y, col):
        d.ellipse((L, y-102, L+124, y+22), fill=col)
        t(L+62, y-6, r['step'], 92, 760, PAPER, a='m')
        m = d.textlength(short(v), font=font(128, 640, True))
        t(RR, y, short(v), 128, 640, col, a='r', serif=True)
        t(xt, y, r['name'].replace("'", '’'), 112, 720, col, width=RR-xt-m-60)
        t(xt, y+88, r['who'].replace("'", '’'), 74, 480, SEC, width=RR-xt)
        t(xt, y+191, '“'+r['words on the card']+'”', 95, 500, INK, serif=True, width=RR-xt)

    for r, v, y in zip(S[:8], money, line):
        row(r, v, y, INK)
        if y != line[7]:
            d.line((xt, y+221, RR, y+221), fill=RULE, width=4)
    y = line[7]+226
    d.line((L, y, RR, y), fill=INK, width=5)
    t(L, y+98, 'And for the backlash, step nine:', 100, 600, RUST, serif=True)
    y += 238
    row(S[8], money[8], y, RUST)
    t(xt, y+286, f'A month later: {short(int(later["dollars committed"]))} for “{LATER}”', 74, 480, SEC, width=RR-xt)
    y += 316
    d.line((L, y, RR, y), fill=INK, width=5)
    y = para(L, y+78, 'Committed is not the same as paid. Most of the money came after most states had adopted the standards. Governors and state school chiefs led the work, and every state decided for itself. Many grants had other goals, too. The order is mine, and some steps ran at the same time. Quotes: Gates Foundation, grants list, Dec. 15, 2026.', 66, RR-L, 500, SEC, 1.22)
    return im.crop((0, 0, W, int(y-28)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
