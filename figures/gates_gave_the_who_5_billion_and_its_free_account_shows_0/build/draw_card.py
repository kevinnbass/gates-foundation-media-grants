"""Draws CARD.png and three previews from the tables."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        lines, y0 = lines+[line], y
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.82, x2+8, y0+size*.25), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=False):
        f, line = font(size, w, serif), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                line, y = '', y+size*lh
            line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y+size*lh

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    Y, R = table('by_year'), {r['giver']: r for r in table('free_account_ranked')}
    gave, free = 'Gates Foundation, main fund, dollars', 'Gates Foundation, free account, dollars'
    total, every = sum(int(r[gave]) for r in Y), sum(int(r['all givers, free account, dollars']) for r in Y)
    need(sum(int(r[free]) for r in Y) == 0 and round(total/1e9, 1) == 5.0, 'the title')
    sums = 'dollars, 2008 to 2025'

    t(L, 230, 'Gates gave the WHO $5 billion,', 224, 600, serif=True, width=RR-L)
    t(L, 460, 'and $0 to its free account.', 224, 600, RUST, serif=True)
    y = para(L, 590, 'The free account holds the donations that the World Health Organization can use most freely. Its official name is “core voluntary contributions account”. Gates is the Gates Foundation.', 76, RR-L, 500, SEC, 1.25)-40
    rule(y)

    # one row a year, all bars on one scale; the first two lists cover two years each, their bars are two rows high and show the average year
    x0, x1, xz, rh = L+390, 2560, 3130, 84
    t(L, y+106, 'What Gates gave each year, in millions', 84, 760)
    t(RR, y+106, 'To the free account', 84, 760, RUST, a='r')
    top = y+146
    y = top
    big = max(int(r[gave]) for r in Y)
    for r in Y:
        n, v = (2 if '-' in r['years'] else 1), int(r[gave])
        h, wide = rh*n, (x1-x0)*v/n/big
        mid = y+h/2
        t(L, mid+22, r['years'].replace('-', '–'), 64, 560, SEC)
        d.rectangle((x0, y+8, x0+wide, y+h-8), fill='#4a4843')
        t(x0+wide+26, mid+23, f'${v/n/1e6:.0f}'+(' a year' if n == 2 else ''), 66, 700)
        need(int(r[free]) == 0, 'a sum in the free account')
        t(xz, mid+25, '$0', 72, 780, RUST, a='m')
        y += h
        d.line((L, y, RR, y), fill=RULE, width=2)
    d.line((x0, top, x0, y), fill=INK, width=4)
    t(L, y+100, 'All 18 years', 72, 760)
    t(x0+130, y+100, f'${total:,}', 90, 780)
    t(xz, y+100, '$0', 100, 800, RUST, a='m')
    y += 145
    rule(y)

    # Gates alone against all donors to the account
    need(total > 2*every, 'more than twice')
    t(L, y+104, 'Gates alone gave the WHO more than twice what all donors put into that account', 84, 760, width=RR-L)
    yy, x0 = y+146, L+860
    for n, v in (('Gates, to the WHO', total), ('All donors, to the free account', every)):
        t(L, yy+70, n, 60, 620, width=830)
        wide = 1900*v/total
        d.rectangle((x0, yy+8, x0+wide, yy+92), fill='#4a4843')
        t(x0+wide+26, yy+73, f'${v/1e9:.2f} billion', 72, 760)
        yy += 104
    y = yy+30
    rule(y)

    # who filled it, on one scale of its own
    t(L, y+104, 'Governments filled the account', 84, 760)
    t(L, y+184, 'To the free account, 2008 to 2025', 60, 500, SEC)
    rows = [(n, int(R[n][sums])) for n in ('United Kingdom', 'Sweden', 'Australia')]
    need([R[n]['rank'] for n, _ in rows] == ['1', '2', '3'] and 'United States' not in R and not any('Gates' in n for n in R), 'the ranking')
    yy, lim = y+226, 330
    for n, v in rows+[('United States', 0), ('Gates', 0)]:
        c = RUST if n == 'Gates' else INK
        t(L, yy+66, n, 60, 620, c)
        wide = lim*v/rows[0][1]
        d.rectangle((L+480, yy+12, L+480+max(wide, 4), yy+84), fill=c if n == 'Gates' else '#4a4843')
        t(L+480+wide+26, yy+68, f'${v/1e6:.0f} million' if v else '$0', 62, 720, c)
        yy += 100

    # WHO's own table: the first four columns and the last one
    X, gapx = 1440, 40
    t(X, y+104, 'The WHO’s list for 2025: the Gates box is empty', 84, 760, width=RR-X)
    t(X, y+184, 'The first four and the last of nine columns. Gates’s total: $321,652,415.', 60, 500, SEC, width=RR-X)
    need(Y[-1]['years'] == '2025' and int(Y[-1][gave]) == 321652415, 'the total for 2025')
    cy, scale = y+226, (RR-X-gapx)/(2535+498)
    for n, gap, mark in (('heading', 0, None), ('gates_2025', 26, '#f3c3ae'), ('pakistan_2025', 26, MARK)):
        cy += gap
        for part, px in ((n, X), (n+'_total', X+round(2535*scale)+gapx)):
            with Image.open(ROOT/'build/crops'/(part+'.png')) as f:
                p = f.convert('RGB')
            if mark and part == n:
                k = Image.new('RGB', p.size, 'white')
                ImageDraw.Draw(k).rectangle((1066, 4, 1550, p.height-6), fill=mark)
                p = ImageChops.multiply(p, k)
            p = p.resize((round(p.width*scale), round(p.height*scale)), Image.Resampling.LANCZOS)
            im.paste(p, (px, round(cy)))
            d.rectangle((px, cy, px+p.width, cy+p.height), outline=INK, width=3)
        cy += p.height
    t(X, cy+82, 'A foundation in Pakistan put in $50,000 that year.', 60, 620, width=RR-X)
    y = max(yy, cy+100)+30
    rule(y)
    y = para(L, y+80, 'Counted: donations to the WHO’s main fund, without members’ dues. Gates’s are listed under set purposes, since 2016 mostly under special programs that mainly fight polio. One Gates gift since 2008, $50 million in 2012, was for “general operating support”; the foundation lists it first under “Global Fund and UNITAID Initiatives”, two other health funds. The bars for 2008–09 and 2010–11 show the average year.', 62, RR-L, 500, SEC, 1.26)
    y = para(L, y+6, 'Sources: WHO, voluntary contributions by fund and by contributor, 16 documents; Gates Foundation, committed grants (Dec. 15, 2026).', 54, RR-L, 480, MUTE, 1.26)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
