"""Draws CARD.png and three previews: the grant's purpose, 13 grants in time, and why WHO's experts said no, then yes."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, TRACK, RUST, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#ece7db', '#b23a14', '#c9bfa8', '#ffe27a'
BOX = (84, 484, 543)  # left, top, right edge of the crop in points of its page
MARKS = ((491.7, 540.6, 486.0), (88.9, 342.6, 502.8))  # x from, x to, top of the line
X0, FIRST, LAST = 1690, 2004, 2013.2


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


def when(month):
    y, m = map(int, month.split('-'))
    return X0+(y+(m-1)/12-FIRST)*(RR-X0)/(LAST-FIRST)


def dollars(n):
    return f'${n/1e6:.1f} million'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=False, mark=()):
        """words in lines; the words from mark[0] to mark[1] stand on yellow"""
        f, lines, line = font(size, w, serif), [], []
        for i, z in enumerate(s.split()):
            if line and d.textlength(' '.join(q for _, q in line)+' '+z, font=f) > width:
                lines.append(line)
                line = []
            line.append((i, z))
        for line in lines+[line]:
            on = [k for k, (i, _) in enumerate(line) if mark and mark[0] <= i <= mark[1]]
            if on:
                a = d.textlength(''.join(q+' ' for _, q in line[:on[0]]), font=f)
                b = d.textlength(' '.join(q for _, q in line[:on[-1]+1]), font=f)
                d.rectangle((x+a-10, y-size*0.86, x+b+10, y+size*0.30), fill=MARK)
            d.text((x, y), ' '.join(q for _, q in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    q = {r['key']: r for r in table('the_record')}
    G = table('the_13_grants')
    who = [r for r in G if r['side'] == 'WHO']
    sums = sum(int(r['dollars committed']) for r in who)
    total = sum(int(r['dollars committed']) for r in G)
    need((len(G), len(who), total) == (13, 2, 33921723), 'the grants')
    big = G[-1]
    need(big['side'] == 'WHO' and big['purpose in the foundation\'s words'] == q['purpose']['the words'], 'the purpose')

    t(L, 200, 'Gates’s foundation funded WHO so studies', 206, 600, serif=True, width=RR-L)
    t(L, 386, '“result in a WHO policy recommendation”', 206, 600, RUST, serif=True, width=RR-L)
    y = para(L, 508, f"{dollars(int(big['dollars committed']))} for the World Health Organization (WHO), which had to judge Gates-funded research.", 70, RR-L, 560, INK, 1.24)
    rule(y-46)

    y += 62
    t(L, y, '1  What the grant was for, in the foundation’s words', 104, 760, width=RR-L)
    words = '“'+q['purpose']['the words']+'”'
    k = words.split().index('result')
    y = para(L, y+150, words, 104, RR-L, 580, INK, 1.26, True, (k, k+5))
    rule(y-58)

    y += 50
    t(L, y, f'2  Eleven grants for research, {dollars(total-sums)}. Two for WHO, {dollars(sums)}.', 104, 760, width=RR-L)
    y = para(L, y+112, '“IPTi”: babies get a malaria drug at their vaccine visits. A bar is a grant, from start to listed end.', 72, RR-L, 540, SEC, 1.22)
    y -= 55
    top = y
    marks = [('yes', 'April 2009: WHO’s experts say yes, with conditions', 0, 'r'), ('no', 'October 2007: WHO’s experts say no', 1, 'r'), ('policy', 'March 2010:', 0, 'l'), ('policy', 'WHO says yes', 1, 'l')]
    step, bar = 93, 73
    first = top+2*100+14
    bottom = first+(len(G)-1)*step+170
    for r in range(len(G)-1):
        d.rectangle((X0, first+r*step, RR, first+r*step+bar), fill='#f3efe5')
    lines = []
    for key, words, j, side in marks:
        x = when(q[key]['when'])
        base = top+72+j*100
        t(x-26 if side == 'r' else x+26, base, words, 80, 660, INK, side, width=None if side == 'r' else RR-x-26)
        lines.append((x, base-62))
    yy = first
    for r in G:
        last = r is big
        h = 150 if last else bar
        c = RUST if r['side'] == 'WHO' else SAND
        a, b = when(r['month']), when(r['listed end'])
        need(b <= RR, 'a bar is too long')
        d.rectangle((a, yy, b, yy+h), fill=c)
        ink = RUST if r['side'] == 'WHO' else INK
        base = yy+h/2+(36 if last else 28)
        t(L, base, r['short name on the card'], 92 if last else 78, 760 if last else 580, ink, width=1110)
        t(X0-34, base, dollars(int(r['dollars committed'])), 92 if last else 78, 760 if last else 640, ink, 'r')
        yy += h+(step-bar)
    for x, a in lines:
        d.line((x, a, x, bottom+10), fill=INK, width=7)
    for year in range(FIRST, int(LAST)+1):
        x = when(f'{year}-01')
        d.line((x, bottom+10, x, bottom+30), fill=MUTE, width=4)
        if year % 2 == 0:
            t(x, bottom+98, str(year), 72, 560, SEC, 'm' if year > FIRST else 'l')
    rule(bottom+136)

    y = bottom+136+110
    need('severe adverse reactions' in q['reactions']['the words'] and 'severe skin reactions' in q['mitigated']['the words'], 'the reason')
    need(q['larger']['the words'] == 'Nor were they reported from larger observational studies.', 'the larger studies')
    t(L, y, '3  Why WHO’s experts said no, and then yes', 104, 760, width=RR-L)
    y = para(L, y+112, 'In 2007, new trials had reported severe skin reactions. WHO’s experts wrote:', 80, RR-L, 560, INK, 1.22)-112
    x0, y0, x1 = BOX
    k = (RR-L)/(x1-x0)
    with Image.open(ROOT/'build/crops/no.png') as c:
        c = c.convert('RGB').resize((RR-L, round(c.height*(RR-L)/c.width)), Image.Resampling.LANCZOS)
    on = Image.new('RGB', c.size, 'white')
    p = ImageDraw.Draw(on)
    for a, b, u in MARKS:
        p.rectangle(((a-x0-1.5)*k, (u-y0-1)*k, (b-x0+1.5)*k, (u-y0+13)*k), fill=MARK)
    c = ImageChops.multiply(c, on)
    y = int(y+40)
    im.paste(c, (L, y))
    d.rectangle((L, y, L+c.width-1, y+c.height-1), outline='#bdb6a6', width=4)
    y += c.height
    t(L, y+78, 'WHO’s expert group, on its meeting of October 2007 (“SP-IPTi” is the treatment)', 72, 540, SEC, width=RR-L)
    y = para(L, y+192, 'In 2009 they had two more trials and a new analysis, which no longer counted the skin reactions as severe. The consortium that Gates’s foundation funded had made that analysis. Larger field studies had not reported such reactions.', 80, RR-L, 560, INK, 1.24)
    rule(y-50)
    y = para(L, y+44, 'WHO’s experts decided, not the foundation. The treatment prevents about 30% of malaria cases in a baby’s first year. Committed isn’t the same as paid.', 76, RR-L, 540, SEC, 1.2)
    y = para(L, y+2, 'Sources: Gates Foundation, list of Dec. 15, 2026. WHO, 2009 and 2010. D’Souza and Parkhurst, 2018. Yellow is mine.', 62, RR-L, 480, MUTE, 1.2)
    return im.crop((0, 0, W, int(y-10)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
