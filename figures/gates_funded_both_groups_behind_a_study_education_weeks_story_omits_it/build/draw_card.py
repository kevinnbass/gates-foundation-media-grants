"""Draws CARD.png and three previews: every Gates grant to the three before the article, and what two stories tell."""
import csv
import math
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RUST, SAND, MARK, LINE = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#b23a14', '#e2b59e', '#ffe27a', '#d9d3c5'
X0, X1, BIG = 210, 2720, 156  # the year 2005, the article of May 24, 2021, the radius of $12 million: kept small, because the largest grants were over
ARTICLE = 2021+(4+23/31)/12
WHAT = {'TNTP': 'teacher-quality group, ran the study', 'Zearn': 'math program, partner in the study', 'Education Week': 'ran the story'}
HIGH = {'TNTP': (420, 690), 'Zearn': (215, 440), 'Education Week': (312, 490)}  # the middle line and the height of a row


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


def dots(rows):
    """one dot a grant: x by month, area by dollars; the largest take the middle, the others move up or down until free"""
    put = []
    for r in sorted(rows, key=lambda r: -int(r['dollars'])):
        year, month = map(int, r['month committed'].split('-'))
        x = X0+(year+(month-.5)/12-2005)/(ARTICLE-2005)*(X1-X0)
        rad = BIG*math.sqrt(int(r['dollars'])/12e6)
        for k in range(400):
            y = (k+1)//2*4*(-1 if k % 2 else 1)
            if all(math.hypot(x-a, y-b) >= rad+c+5 for a, b, c, _ in put):
                break
        put.append((x, y, rad, r))
    return put


def money(n):
    m = f'{n/1e6:.2f}'.rstrip('0').rstrip('.') if n < 1e6 else f'{n/1e6:.1f}'.replace('.0', '')
    return f'${m}M'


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
        """words with line breaks; the pieces in mark stand on yellow"""
        f, lines, i = font(size, w, serif), [], 0
        on = [False]*len(s)
        for m in mark:
            need(s.count(m) == 1, 'marked words: '+m)
            on[s.index(m):s.index(m)+len(m)] = [True]*len(m)
        while i < len(s):
            j = i
            while True:
                k = s.find(' ', j+1)
                k = len(s) if k < 0 else k
                if d.textlength(s[i:k], font=f) > width and j > i:
                    break
                j = k
                if k == len(s):
                    break
            lines.append((i, j))
            i = j+1
        for a, b in lines:
            k = a
            while k < b:
                if on[k]:
                    e = k
                    while e < b and on[e]:
                        e += 1
                    d.rectangle((x+d.textlength(s[a:k], font=f)-8, y-size*.86, x+d.textlength(s[a:e], font=f)+8, y+size*.28), fill=MARK)
                    k = e
                k += 1
            d.text((x, y), s[a:b], fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    G = [r for r in table('commitments') if r['before May 2021'] == 'yes']
    S = {r['to']: r for r in table('totals')}
    q = {r['key']: r['the words'] for r in table('the_words')}
    before = lambda n: int(S[n]['dollars before May 2021'])
    need(len(G) == int(S['all three']['grants before May 2021']) and sum(int(r['dollars']) for r in G) == before('all three'), 'the sum of the dots')

    t(L, 222, 'Gates funded both groups behind a study.', 212, 600, serif=True, width=RR-L)
    t(L, 428, 'Education Week’s story omits it.', 212, 600, RUST, serif=True, width=RR-L)
    y = para(L, 552, 'In May 2021 Education Week ran its story on the math study. Since July 2005, the Gates Foundation had committed '
             f'${before("all three")/1e6:.1f} million in {len(G)} grants to Education Week and the two groups.', 80, RR-L, 560, INK, 1.24)
    d.line((L, y-46, RR, y-46), fill=INK, width=4)
    y += 66
    t(L, y, '1  Each of the three still had a Gates grant when the story ran', 108, 760, width=RR-L)
    y += 104
    x = L
    for c, s in ((RUST, 'term included May 2021'), (SAND, 'term was over')):
        d.ellipse((x, y-58, x+60, y+2), fill=c)
        x += 82+t(x+82, y, s, 78, 560)+90
    t(x-20, y, 'one dot = one grant, area = dollars, smallest: $10,000', 78, 560, SEC, width=RR-x+20)
    y += 60
    top = y
    t(X1+50, y+62, 'By May 2021', 78, 700)
    for n in ('TNTP', 'Zearn', 'Education Week'):
        rows = [r for r in G if r['to'] == n]
        middle, h = HIGH[n]
        if n != 'TNTP':
            d.line((L, y, RR, y), fill=LINE, width=4)
        x = L+t(L, y+92, n, 100, 760)
        t(x+30, y+92, WHAT[n], 78, 540, SEC)
        mid = y+middle
        d.line((X0-60, mid, X1, mid), fill=LINE, width=4)
        P = dots(rows)
        for a, b, rad, r in P:
            d.ellipse((a-rad, mid+b-rad, a+rad, mid+b+rad), fill=RUST if r['term covers May 2021'] == 'yes' else SAND, outline=PAPER, width=3)
        for a, b, rad, r in P:
            if r['term covers May 2021'] == 'yes':
                continue
            s = money(int(r['dollars']))
            if rad > 98:
                t(a, mid+b+28, s, 80, 700, a='m', width=rad*1.72)
            elif b > 100 or n == 'Zearn':
                t(a-rad-18, mid+b+26, s, 76, 620, a='r')
            elif r['grant'] == 'OPP1141577':
                t(a+rad+18, mid+b+26, s, 76, 620)
            elif r['grant'] == 'OPP1176896':
                t(a+32, mid+b+rad+78, s, 76, 620, a='m')
            elif b > 0 or (b == 0 and any(abs(a-e) < rad+70 and f < 0 for e, f, _, _ in P)):
                t(a, mid+b+rad+78, s, 76, 620, a='m')
            else:
                t(a, mid+b-rad-22, s, 76, 620, a='m')
        run = [p for p in P if p[3]['term covers May 2021'] == 'yes']
        low = max(b+rad for _, b, rad, _ in run)
        k = len(run)
        t(X1-36, mid+low+86, f"{k} grant{'s' if k > 1 else ''}, {money(int(S[n]['their dollars'])) if k > 1 else '$1.15M'}", 80, 720, RUST, a='r')
        t(X1+50, mid+20, f'${before(n)/1e6:.1f}M', 186, 640, INK, serif=True)
        t(X1+56, mid+116, f'in {len(rows)} grants', 80, 560, SEC)
        if n == 'Zearn':
            z = next(r for r in rows if r['grant'] == 'INV-016565')
            need('data and research capabilities' in z['purpose on the list'], 'the words of the grant to Zearn')
            t(L, mid+100, f"One of them, June 2020: ${int(z['dollars']):,}", 74, 680, RUST)
            t(L, mid+184, 'to extend “data and research capabilities”', 74, 560, RUST)
        y += h
    d.line((X1, top, X1, y), fill=INK, width=9)
    d.line((X0-60, y, X1, y), fill=INK, width=4)
    for yr in range(2005, 2021, 5):
        x = X0+(yr-2005)/(ARTICLE-2005)*(X1-X0)
        d.line((x, y, x, y+24), fill=INK, width=4)
        t(x, y+100, str(yr), 78, 560, SEC, a='m')
    t(X1-14, y+100, 'May 24, 2021: story', 78, 720)
    y += 158
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 116
    t(L, y, '2  Only the later story names the Gates money', 108, 760, width=RR-L)
    y += 106
    t(L, y, 'May 2021, the story on the study. It names both groups, but Gates is nowhere on the page:', 78, 640, SEC, width=RR-L)
    y = para(L+44, y+108, '“'+q['opening']+'”', 83, RR-L-44, 480, INK, 1.22, True, ('co-sponsored by a curriculum company',))
    y += 26
    t(L, y, 'October 2022, a story on the Gates Foundation. It links to the first story and adds:', 78, 640, RUST, width=RR-L)
    y = para(L+44, y+108, '“'+q['ties'].strip('()')+'”', 83, RR-L-44, 480, INK, 1.22, True,
             ('have received grants from the Gates Foundation', 'receives sustaining support from the foundation'))
    d.line((L, y-34, RR, y-34), fill=INK, width=4)
    y = para(L, y+52, 'The grants were for many purposes. No record here says that one paid for the study or the story. Committed is not paid. Both pages as online on Dec. 30, 2026.', 80, RR-L, 540, SEC, 1.22)
    y = para(L, y+2, 'Sources: Gates Foundation, list of grants, Dec. 15, 2026; Education Week. The yellow is mine.', 72, RR-L, 480, MUTE, 1.22)
    return im.crop((0, 0, W, int(y)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
