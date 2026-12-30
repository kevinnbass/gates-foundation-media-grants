"""Draws CARD.png and two previews: the six receivers, the sentence of the return, three years, and whose money it is."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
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

    G, Y, S, V, HA = [table(n) for n in ('the_2024_list', 'the_three_years', 'the_sentences', 'who_gave', 'the_harris_ads')]
    pol, allg = 'marked as political, dollars', 'all grants of 2024 to it, dollars'
    P = [int(r[pol]) for r in G]
    q = {r['key']: r['its words'] for r in S}
    yr = {r['year']: int(r['political campaign spending, dollars']) for r in Y}
    every = {r['year']: int(r['all grants, dollars']) for r in Y}['2024']
    need(len(G) == 6 and sum(P) == yr['2024'] == 11135000 and P == sorted(P, reverse=True), 'the six')
    took, op = [sum(int(r[c]) for r in V) for c in ('contributions taken in, dollars', 'from Open Philanthropy Action Fund, dollars')]
    need((took, op, int(HA[0]['dollars, 2024'])) == (156006073, 49983346, 251500000), 'the givers')
    need(q['why'] == q['why2023'] == q['why2025'], 'the same sentence three times')
    usd = lambda n: f'${n:,}'

    t(L, 226, 'Bill Gates’s climate network put $11 million', 212, 600, serif=True, width=RR-L)
    t(L, 436, 'into election politics in 2024', 212, 600, RUST, serif=True, width=RR-L)
    para(L, 560, 'Breakthrough Energy Action, a nonprofit in the network that Gates founded, marked the money as political campaign spending on its own tax return.', 68, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, 700, RR, 700), fill=INK, width=4)

    # 1: the six
    x1, X2 = 2060, 2210
    k = (x1-L-500)/yr['2024']  # one scale for all bars
    top = 806
    y = top
    t(L, y, f'1  Six groups got {usd(sum(P))}', 80, 780, width=x1-L)
    for c, s in ((RUST, 'marked as political campaign spending'), (SAND, 'its other grants to the same group in 2024')):
        y += 76
        d.rectangle((L, y-42, L+48, y+6), fill=c)
        t(L+70, y, s, 58, 520, SEC)
    y += 122
    for r, v in zip(G, P):
        a = int(r[allg])
        t(L, y, r['who'], 80, 720)
        t(x1, y, usd(v), 90, 640, RUST, a='r', serif=True)
        y = para(L, y+72, r['what it is, in short'], 58, x1-L, 480, SEC, 1.2, serif=False)-58*1.2
        d.rectangle((L, y+26, L+round(a*k), y+88), fill=SAND)
        d.rectangle((L, y+26, L+round(v*k), y+88), fill=RUST)
        y += 222
    low1 = y-112

    # 2: the sentence of the return
    y = top
    t(X2, y, '2  The return says what for', 80, 780, width=RR-X2)
    b0 = y+46
    d.rectangle((X2, b0, RR, b0+1040), fill='#ffffff', outline='#8d877a', width=4)
    t(X2+44, b0+82, 'SCHEDULE C', 60, 800)
    t(RR-44, b0+82, 'Form 990, 2024', 56, 560, a='r')
    d.line((X2, b0+116, RR, b0+116), fill='#8d877a', width=3)
    t(X2+44, b0+194, 'Political campaign activity expenditures', 48, 480, width=870)
    t(RR-44, b0+194, usd(yr['2024']), 58, 700, a='r')
    d.line((X2, b0+230, RR, b0+230), fill='#8d877a', width=3)
    ye = para(X2+44, b0+322, q['why'], 72, RR-X2-80, 560, lh=1.28, serif=False, mark='PROMOTE CANDIDATES WHO ARE ENVIRONMENTAL CHAMPIONS.')
    need(ye < b0+1090, f'sentence {ye-b0}')
    para(X2, b0+1112, 'Typeset from the return’s data, the yellow is mine. The same sentence stands in its returns for 2023 and 2025. It names no candidate.', 54, RR-X2, 480, SEC, 1.24, serif=False)

    # the ads
    y = b0+1330
    d.line((X2, y, RR, y), fill=INK, width=4)
    y = para(X2, y+80, 'From the $55 million Harris ad announcement, August 2024:', 60, RR-X2, 740, lh=1.18, serif=False)
    champ = 'There is only one climate champion in this race, Kamala Harris'
    need(champ in q['champion'], 'champion')
    ye = para(X2, y+32, '“'+champ+' …”', 88, RR-X2, 560, RUST, lh=1.12)
    ye = para(X2, ye+4, 'The president of Climate Power Action, funded by Climate Power. FF PAC was a partner in the ads.', 56, RR-X2, 480, SEC, 1.22, serif=False)
    low = max(low1, ye-20)

    # 3: three years on the same scale
    y3 = low+20
    d.line((L, y3, RR, y3), fill=INK, width=4)
    y = y3+100
    t(L, y, '3  2024 was the big year', 80, 780, width=x1-L)
    y += 54
    for r in ('2023', '2024', '2025'):
        v = yr[r]
        d.rectangle((L+206, y, L+206+round(v*k), y+104), fill=RUST)
        t(L, y+78, r, 72, 700)
        t(L+206+round(v*k)+20, y+76, usd(v), 60, 720, RUST, width=x1-L-206-round(v*k)+60)
        y += 136
    # 4: whose money
    share = round(100*op/took)
    t(X2, y3+100, '4  Whose money is it?', 80, 780, width=RR-X2)
    ye = para(X2, y3+204, 'Its returns name no givers. How much, if any, came from Gates isn’t known.', 96, RR-X2, 600, RUST, lh=1.1)
    y = max(y, ye-30)+10
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in ((f'{share}% of the gifts the group booked since 2020 came from Open Philanthropy’s action fund, by that fund’s own returns. {usd(every-yr["2024"])} of its {usd(every)} in grants in 2024 wasn’t marked as political. The giving is legal and was reported. None of the papers I read ties a given dollar to the Harris ads.', INK, 64),
                      ('Sources: tax returns (IRS); EDF Action, August 20, 2024; Breakthrough Energy. All addresses are on the page.', MUTE, 50)):
        y = para(L, y+n*1.14, s, n, RR-L, 520 if col == INK else 470, col, lh=1.22, serif=False)-n*1.22+18
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
