"""Draws CARD.png and three previews: a page of the study, a page of the climate guide, and the four groups side by side."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, PALE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#d8d2c4', '#f6df8e'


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
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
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
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    G, M = table('four_groups'), table('gates_grants_to_the_lab')
    pct = [int(r['percent, study page 4']) for r in G]
    total = sum(int(r['dollars committed']) for r in M)
    need(len(G) == 4 and sum(pct) == 100 and pct[0] == 30 and len(M) == 4 and total == 12957659, 'the groups and the grants')

    def crop(name, x, y):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            im.paste(z.convert('RGB'), (x, y))
            d.rectangle((x-3, y-3, x+z.width+2, y+z.height+2), outline='#bdb6a6', width=3)
            return y+z.height

    t(L, 200, 'A Gates-funded study has a name', 206, 600, serif=True, width=RR-L)
    x = L+t(L, 412, 'for you: ', 206, 600, serif=True)
    t(x, 412, '“Don’t Tread on Me”', 206, 600, RUST, serif=True, width=RR-x)
    t(L, 526, 'Harmony Labs, a New York lab, sorted Americans into four groups. This is what it wrote about one of them.', 64, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)

    t(L, 676, '1  The study, paid for by the Gates Foundation, 2020', 80, 780, width=RR-L)
    low = crop('study.png', L+3, 722)
    x = 2340
    z = t(x, 868, f'{pct[0]}%', 200, 700, RUST, serif=True)
    para(x+z+40, 788, 'of the people in the study are in this group', 56, RR-x-z-40, 550, SEC, serif=False, lh=1.24)
    t(x, 1040, f'${total/1e6:.2f} million', 176, 700, RUST, serif=True, width=RR-x)
    t(x, 1116, 'promised to the lab by the Gates Foundation', 52, 550, SEC, width=RR-x)
    t(x, 1180, 'since 2019, in four grants', 52, 550, SEC, width=RR-x)
    y = low+50
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+104, '2  Then the lab wrote tips on how to write for them, 2024', 80, 780, width=RR-L)
    t(L, y+180, 'This guide was made for a climate group, Earth Alliance, not for the Gates Foundation. Page 22, cut out.', 56, 500, SEC, width=RR-L)
    y = crop('tips.png', L+3, y+222)+50
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+104, '3  All four groups, in the lab’s words', 80, 780)
    cols = (L, 1130, 2010, 2650)
    for x, a, b in zip(cols, ('Name and share', 'Who they are', 'How they’d solve poverty', 'Their “kryptonite”'), ('in the study of 2020', 'in the study of 2020', 'in the study of 2020', 'in the climate guide')):
        t(x, y+190, a, 50, 650, SEC)
        t(x, y+248, b, 50, 450, MUTE)
    y += 280
    for i, r in enumerate(G):
        c = RUST if i == 0 else INK
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(cols[0], y+74, r['group'].replace("'", '’'), 66, 800, c)
        d.rectangle((cols[0], y+100, cols[0]+pct[i]*22, y+142), fill=c if i == 0 else '#a39d8f')
        t(cols[0]+pct[i]*22+18, y+140, f'{pct[i]}%', 56, 700, c)
        para(cols[1], y+70, r['who they are, study page 21'], 56, cols[2]-cols[1]-50, 480, lh=1.2)
        para(cols[2], y+70, r['what will solve poverty, study page 21'], 62, cols[3]-cols[2]-40, 600, c, lh=1.2)
        para(cols[3], y+70, r['kryptonite, climate guide'], 62, RR-cols[3], 600, c, lh=1.2)
        y += 172
    y += 16
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('The left has its group, too: the study calls People Power “super-progressive”. Gates did not pay for the climate guide or for the lab’s health work.', 550, SEC),
                       ('The people whose viewing was measured agreed to it and are paid. Promised isn’t the same as paid, and the grants are not all for this study. The marks are ours.', 550, SEC),
                       ('Sources: Harmony Labs, “Audiences for Poverty Narratives in the U.S. media” and “Audiences for climate comms”; the Gates Foundation’s list of grants, Dec. 15, 2026.', 450, MUTE)):
        y += 68
        t(L, y, s, 50, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
