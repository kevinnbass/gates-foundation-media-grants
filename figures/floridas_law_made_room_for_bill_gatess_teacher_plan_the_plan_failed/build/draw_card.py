"""Draws CARD.png and two previews: the Florida House analysis, the first draft and the Senate analysis, the largest Gates grants in Florida, who paid, and what the evaluation found."""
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

    F, PAID, S, LAW = [table(n) for n in ('every_gates_grant_in_florida', 'who_paid_in_tampa', 'the_sentences', 'the_law_in_two_versions')]
    q = {r['key']: r['its words'] for r in S}
    A = [int(r['dollars committed']) for r in F]
    M = [float(r['million dollars, November 2009 to June 2016']) for r in PAID[:3]]
    need(len(F) == 434 and A == sorted(A, reverse=True) and A[0] == 80870000 and A[1] < 75000000, 'the Florida grants')
    need(M == [81, 134.6, 44.2] and PAID[4]['million dollars, November 2009 to June 2016'] == '262.2', 'who paid')
    k, k3 = 20.6, 10.2  # pixels a million dollars, the grants and who paid

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as c:
            c = c.convert('RGB').resize((width, round(c.height*width/c.width)), Image.Resampling.LANCZOS)
        im.paste(c, (x, y))
        return y+c.height

    t(L, 226, 'Florida’s law made room for Bill Gates’s', 212, 600, serif=True, width=RR-L)
    t(L, 436, 'teacher plan. The plan failed.', 212, 600, RUST, serif=True, width=RR-L)
    para(L, 560, 'His foundation paid the schools of Tampa, in Hillsborough County, to try a new way of grading teachers. Then Florida passed its own law on that, and it had an exception.', 70, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, 700, RR, 700), fill=INK, width=4)

    # 1: the House analysis
    y = 806
    t(L, y, '1  The House analysis of the 2011 law names the Gates grant', 80, 780)
    b0 = y+46
    d.rectangle((L, b0, RR, b0+750), fill='#ffffff')
    e = crop('house_page_16_exempt.png', L+40, b0+24, RR-L-80)
    t((L+RR)//2, e+44, '. . .', 60, 600, MUTE, a='m')
    e = crop('house_page_16_gates_grant.png', L+40, e+74, RR-L-80)
    need(b0+700 < e+30 < b0+800, f'box {e-b0}')
    d.rectangle((L, e+31, RR, b0+810), fill=PAPER)
    d.rectangle((L, b0, RR, e+30), outline='#8d877a', width=4)
    y = para(L, e+112, 'Florida House, final bill analysis, page 16. The yellow is mine. The law names neither Gates nor the county. To keep the exception, the county would later have to show better progress than other districts.', 62, RR-L, 520, SEC, 1.26, serif=False)

    # 2: the first draft and the Florida grants
    top = round(y-62*1.26+62)
    x1, X2 = 1960, 2120
    d.line((L, top, x1, top), fill=INK, width=4)
    y = top+100
    t(L, y, '2  The first draft set a bar: $75 million', 80, 780, width=x1-L)
    need('Any school district that receives a grant of at least $75 million from a private foundation' in LAW[0]['its words'] and 'may seek an annual exemption' in LAW[0]['its words'], 'the first draft')
    y = para(L, y+128, '“Any school district that receives a grant of at least $75 million from a private foundation ... may seek an annual exemption”', 92, x1-L, 560, lh=1.12, mark='at least $75 million from a private foundation')
    y = para(L, y+48, 'Only one Gates grant in Florida was ever that big', 74, x1-L, 760, RUST, 1.16, serif=False)
    y += 22
    g0, xb = y-50, L+round(75*k)
    for r, v in zip(F[:3], A):
        me = v == A[0]
        t(L, y+20, r['receiver']+', '+r['month committed'][:4], 62, 740 if me else 560, RUST if me else INK, width=1400)
        d.rectangle((L, y+44, L+round(v/1e6*k), y+124), fill=RUST if me else SAND)
        s = f'${v/1e6:.1f} million'
        if me:
            t(L+30, y+106, s, 66, 760, PAPER)
        else:
            t(L+round(v/1e6*k)+24, y+106, s, 62, 700)
        y += 200
    for yy in range(int(g0), int(y)-70, 34):
        d.line((xb, yy, xb, yy+20), fill=GREEN, width=8)
    t(xb-24, y-90, '$75 million', 68, 780, GREEN, a='r')
    y = para(L, y+20, f'The three largest of {len(F)} Gates grants in Florida, dollars committed. The foundation had announced $100 million for Tampa. Other foundations weren’t counted.', 58, x1-L, 500, SEC, 1.24, serif=False)
    y += 84
    y = para(L, y, 'The Senate’s analysis names the county', 74, x1-L, 760, RUST, 1.16, serif=False)
    need('the annual exemption it is eligible for' in q['eligible'] and q['eligible'].startswith('Hillsborough County'), 'the Senate analysis')
    y = para(L, y+24, '“... the annual exemption it is eligible for ...”', 92, x1-L, 560, lh=1.12, mark='it is eligible for')
    y = para(L, y, 'Florida Senate, February 10, 2011. “It” is Hillsborough County. The final law has no $75 million bar.', 58, x1-L, 500, SEC, 1.24, serif=False)
    low1 = y-58*1.24

    # 3: who paid
    d.line((X2, top, RR, top), fill=INK, width=4)
    y = top+100
    t(X2, y, '3  The public paid over two thirds', 80, 780, width=RR-X2)
    y = para(X2, y+84, 'Who paid the $262.2 million that the plan cost in Tampa by June 2016', 62, RR-X2, 480, SEC, 1.24, serif=False)
    y += 40
    for r, v, c in zip(PAID, M, (RUST, INK, INK)):
        t(X2, y, r['who'].replace("'", '’'), 66, 740, c)
        d.rectangle((X2, y+26, X2+round(v*k3), y+146), fill=c)
        t(X2+30 if v > 50 else X2+round(v*k3)+24, y+112, f'${v:g} million', 74, 720, PAPER if v > 50 else INK)
        y += 231
    y = para(X2, y-20, 'About 1% came from local gifts.', 58, RR-X2, 480, SEC, 1.24, serif=False)

    # 4: the evaluation
    y += 10
    d.line((X2, y, RR, y), fill=INK, width=4)
    y += 100
    t(X2, y, '4  What the evaluation found', 80, 780, width=RR-X2)
    y += 86
    need('failed to achieve its goals for improved student achievement and graduation, although the sites did implement improved measures of teaching effectiveness' in q['failed'], 'the finding')
    y = para(X2, y+30, '“... failed to achieve its goals for improved student achievement and graduation, although the sites did implement improved measures of teaching effectiveness.”', 84, RR-X2, 560, RUST, lh=1.1, mark='failed to achieve its goals')
    y = para(X2, y+4, 'One of the two evaluators, on the final report of 2018. Gates’s foundation paid for it. It covers Tampa and six other places together.', 58, RR-X2, 500, SEC, 1.24, serif=False)
    low2 = y-58*1.24
    print('columns end', round(low1), round(low2)) if '--write' in sys.argv else None
    y = max(low1, low2)+56
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in (('Tampa could keep its own version of two rules, and raises there still had to follow students’ results. The school board and the union helped to draw up the plan, and both houses voted for the law. The evaluators say that they may have missed later effects.', INK, 66),
                      ('Sources: Florida House and Senate, 2011; Gates Foundation’s list of grants, December 15, 2026; RAND and American Institutes for Research, 2018; Education Week. All addresses are on the page.', SEC, 54)):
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
