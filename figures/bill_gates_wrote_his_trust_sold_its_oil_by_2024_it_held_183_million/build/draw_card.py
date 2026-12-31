"""Draws CARD.png and three previews: seven years of oil and gas stock, company by company, and the words of Bill Gates."""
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

    R, Y, S = [table(n) for n in ('oil_stock_by_year', 'the_five_years', 'the_sentences')]
    val = {(r['end of year'], r['company']): int(r['market value, dollars']) for r in R}
    q = {r['key']: r['its words'] for r in S}
    A = table('oil_stock_end_of_2019')
    val.update({('2019', r['company']): int(r['market value, dollars']) for r in A})
    years = ['2019']+[r['end of year'] for r in Y]
    tot = {r['end of year']: int(r['oil and gas stock, dollars']) for r in Y}
    tot['2019'] = sum(int(r['market value, dollars']) for r in A)
    trust = int(Y[-1]['whole trust at market value, dollars'])
    names = list(dict.fromkeys(r['company'] for r in sorted(R+A, key=lambda r: -max(v for (y, c), v in val.items() if c == r['company']))))
    need(all(sum(v for (a, c), v in val.items() if a == y) == tot[y] for y in years) and len(val) == len(R)+len(A), 'the sums')
    need(years == ['2019', '2020', '2021', '2022', '2023', '2024', '2025'] and tot['2025'] == 229579169, 'the years')
    m = lambda n: f'{n/1e6:.1f}'

    t(L, 224, 'Gates wrote his trust sold its oil.', 226, 600, serif=True, width=RR-L)
    t(L, 434, f'By 2025 it held ${tot["2025"]//10**6}M.', 226, 600, RUST, serif=True, width=RR-L)  # whole millions, never rounded up
    para(L, 556, 'Oil and gas stock on the tax returns of the trust that holds the Gates Foundation’s money, at year-end value.', 66, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, 612, RR, 612), fill=INK, width=4)

    # 1: seven bars, and every company under its bar
    x1, X2 = 2130, 2290
    x0, step, bw = L+560, (x1-L-560)/7, 178
    top = 720
    t(L, top, f'1  Down to ${m(tot["2020"])} million, then up every year', 80, 780, width=x1-L)
    base, k = top+1330, 1090/max(tot.values())
    mid = [x0+step*(i+.5)+14 for i in range(7)]
    d.rectangle((L, top+66, L+48, top+114), fill=RUST)
    t(L+70, top+108, 'Inpex, a Japanese', 58, 620, SEC)
    t(L+70, top+172, 'oil and gas producer', 58, 620, SEC)
    d.rectangle((L, top+214, L+48, top+262), fill=SAND)
    t(L+70, top+256, 'other oil and gas', 58, 520, SEC)
    t(L+70, top+320, 'companies', 58, 520, SEC)
    for x, y in zip(mid, years):
        a, b = tot[y]*k, val[y, 'Inpex']*k
        d.rectangle((x-bw/2, base-round(a), x+bw/2, base), fill=SAND)
        d.rectangle((x-bw/2, base-round(b), x+bw/2, base), fill=RUST)
        t(x, base-round(a)-28, '$'+m(tot[y]), 58, 640, serif=True, a='m')
    d.line((L, base, x1, base), fill=INK, width=4)
    P = table('inpex_price_and_stake')
    up = lambda c: float(P[-1][c])/float(P[0][c])
    pr, st = up('US-traded share of Inpex, closing price, dollars'), up('stake on the return, dollars')
    need(round(st/pr) == 3, 'three times')
    yn = top+530
    t(L, yn-84, '2024 against 2020', 58, 760, width=530)
    for a, b in (('Price of an Inpex share:', pr), ('The trust’s Inpex stake:', st)):
        t(L, yn, a, 54, 560, SEC, width=520)
        t(L, yn+92, f'{b:.1f} times as '+('big' if b == st else 'high'), 78, 640, RUST if b == st else INK, serif=True, width=530)
        yn += 200
    para(L, yn+4, 'So, by our estimate, about 3 times as many shares.', 54, 500, 560, INK, 1.24, serif=False)
    y0 = base+80
    t(L, y0, '$ million, end of', 54, 520, SEC)
    for x, y in zip(mid, years):
        t(x, y0, y, 66, 760, a='m')
    y0 += 30
    for n in names:
        d.line((L, y0, x1, y0), fill=RULE, width=3)
        me = n == 'Inpex'
        t(L, y0+70, n if n != 'Japan Petroleum Exploration' else 'Japan Petroleum', 58, 760 if me else 600, RUST if me else INK, width=550)
        if n == 'Japan Petroleum Exploration':
            t(L, y0+128, 'Exploration', 58, 600)
        for x, y in zip(mid, years):
            v = val.get((y, n))
            t(x, y0+70, m(v) if v else '–', 60, 760 if me else 560, RUST if me else INK if v else MUTE, a='m')
        y0 += 158 if n == 'Japan Petroleum Exploration' else 110
    low1 = y0

    # 2: the person and the reason
    t(X2, top, '2  His reason for selling', 80, 780, width=RR-X2)
    with Image.open(ROOT/'build/crops/bill_gates_2021.png') as c:
        ph = c.convert('RGB').resize((460, 518), Image.Resampling.LANCZOS)
    im.paste(ph, (X2, top+50))
    xx = X2+500
    t(xx, top+110, 'Bill Gates,', 70, 760)
    para(xx, top+190, 'in his climate book of 2021, as printed by The Nation and IBTimes UK', 56, RR-xx, 480, SEC, 1.24, serif=False)
    why = 'I don’t want to profit if their stock prices go up because we don’t develop zero-carbon alternatives.'
    need(why in q['reason'], 'the reason')
    ye = para(X2, top+690, '“'+why+'”', 100, RR-X2, 600, RUST, lh=1.1)
    need(q['sold'].startswith('So in 2019, I divested all my direct holdings'), 'sold')
    ye = para(X2, ye+20, '“'+q['sold'].replace("'", '’')+'”', 68, RR-X2, 500, lh=1.24, mark='as did the trust')
    ye = para(X2, ye+6, 'Stock held through a fund isn’t “direct”.', 60, RR-X2, 520, SEC, 1.24, serif=False)

    # 3: the return
    y = ye+4
    d.line((X2, y, RR, y), fill=INK, width=4)
    t(X2, y+100, '3  BP and Inpex are on its 2025 return', 80, 780, width=RR-X2)
    b0 = y+140
    rows = sorted((r for r in R if r['end of year'] == '2025'), key=lambda r: r['name on the return'])
    d.rectangle((X2, b0, RR, b0+120+len(rows)*84), fill='#ffffff', outline='#8d877a', width=4)
    t(X2+36, b0+78, 'CORPORATE STOCK', 50, 800)
    t(RR-36, b0+78, 'market value', 50, 560, a='r')
    d.line((X2, b0+108, RR, b0+108), fill='#8d877a', width=3)
    yy = b0+178
    for r in rows:
        if r['company'] == 'Inpex':
            d.rectangle((X2+20, yy-56, RR-20, yy+18), fill=MARK)
        t(X2+36, yy, r['name on the return'], 48, 600, width=850)
        t(RR-36, yy, f"{int(r['market value, dollars']):,}", 52, 640, a='r')
        yy += 84
    para(X2, b0+120+len(rows)*84+72, 'Listed as the trust’s own stock, not as shares in a fund. Four of 631 named lines, typeset from the return’s data. The yellow is mine.', 54, RR-X2, 500, SEC, 1.24, serif=False)
    low2 = b0+120+len(rows)*84+72+62+92

    # 4: who decides
    y = max(low1, low2)+44
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '4  The foundation’s staff has no say. The trustee is Bill Gates.', 80, 780, width=RR-L)
    say = 'With the exception of Bill, the foundation’s board and staff have no influence over trust investment decisions'
    need(q['exception'].startswith(say), 'the exception')
    y = para(L, y+216, '“'+say+' …”', 88, RR-L, 560, RUST, lh=1.14, mark='')
    t(L, y-14, 'The foundation’s own page. The return for 2025 lists Gates as “TRUSTEE AND CEO” of the trust.', 58, 500, SEC, width=RR-L)
    y += 36
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in ((f'The gain is for the charity, not for Gates. In 2021 a Gates spokesperson said outside managers “act independently and Bill does not direct those investments”. No paper I read says who chose Inpex. The trust had nearly $1.4 billion in fossil fuel companies in 2013 and sold most of that. The stock here is about a quarter of 1 percent of its ${trust/1e9:.1f} billion.', INK, 74),
                      ('– means not on that year’s list. Oil services, conglomerates, gas utilities, funds and bonds are left out. Rounded, so a column can be off by 0.1. JXTG is now Eneos. Sources: tax returns, The Nation, Bloomberg, IBTimes UK, Gates Foundation, Citibank, Yahoo Finance. Photo: © European Union, 2021, CC BY 4.0, cropped.', SEC, 60)):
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
