"""Draws CARD.png and three previews: four results for Nigeria as pairs of bars, two passages of the evaluation, the promise and the end."""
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

    R = {int(r['column']): r for r in table('the_fifteen_results_in_nigeria')}
    S = {r['key']: r['the words'] for r in table('the_sentences')}
    G = table('every_gates_grant_to_agra')
    need([i for i, r in R.items() if r['on the card'] == 'yes'] == [1, 4, 9, 13], 'the four')

    def said(key, words):
        """words that stand on the card in quotation marks must stand in the table"""
        need(words in S[key], 'not in the table: '+words)
        return words

    t(L, 196, 'In Nigeria, Gates-backed farmers grew more', 190, 600, serif=True, width=RR-L)
    x = L+t(L, 382, 'corn. ', 186, 600, serif=True)
    t(x, 382, 'More reported food insecurity.', 186, 600, RUST, serif=True, width=RR-x)
    y = para(L, 514, 'Farmers in AGRA, a program that the Gates Foundation helped to fund, beside similar farmers in the same districts. Survey of 2020. The foundation paid the evaluators, too.', 80, RR-L, 500, SEC, 1.22, serif=False)
    d.line((L, y-34, RR, y-34), fill=INK, width=4)

    # 1: five results, two bars each
    y = round(y)+60
    t(L, y, '1  More advice, better seed, more corn. And more reported food insecurity.', 80, 780, width=RR-L)
    y += 84
    d.rectangle((L, y-46, L+56, y+6), fill=RUST)
    z = L+80+t(L+80, y, 'farmers in the program', 60, 640)
    d.rectangle((z+70, y-46, z+126, y+6), fill=SAND)
    t(z+150, y, 'similar farmers in the same districts', 60, 640)
    y += 40
    X0, X1, BH, PITCH = 1180, 2960, 112, 304
    names = {1: ('Had met with', 'a farm adviser'), 4: ('Planted improved', 'corn seed'), 9: ('Corn harvest on the', 'same amount of land'), 13: ('Reported food', 'insecurity, past year')}
    for i in (1, 4, 9, 13):
        r = R[i]
        a, b = float(r['farmers in the program']), float(r['neighbors'])
        food, corn = i == 13, i == 9
        if food:
            d.rectangle((L-40, y, RR+40, y+PITCH), fill='#fbe6da')
        elif i != 1:
            d.line((L, y, RR, y), fill=RULE, width=4)
        mid = y+PITCH//2
        for j, s in enumerate(names[i]):
            t(L, mid-16+j*88, s, 80, 780 if food else 660, RUST if food else INK, width=X0-L-40)
        k = (X1-X0)/(3240 if corn else 69)
        for j, (v, col) in enumerate(((a, RUST), (b, SAND))):
            v = v if corn else 100*v
            yy = mid-BH-5+j*(BH+10)
            x1 = X0+round(v*k)
            d.rectangle((X0, yy, x1, yy+BH), fill=col)
            n = f'{int(v+.5):,}' if corn else ('about ' if food and j == 0 else '')+f'{int(v+.5)}'
            n += ' kg a hectare' if corn else ' in 100'
            wide = d.textlength(n, font=font(74, 720))
            if x1-X0 > wide+60:
                t(X0+28, yy+BH-33, n, 74, 720, PAPER if j == 0 else INK)
            else:
                t(x1+24, yy+BH-33, n, 74, 720, RUST if j == 0 else INK)
        p = r['percent printed in the main report, page 39']
        t(RR, mid+26, p, 190 if food else 158, 640, RUST if food else INK, a='r', serif=True)
        t(RR, mid+108, 'more likely' if food else 'more', 66, 640, RUST if food else SEC, a='r')
        y += PITCH
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: the two passages
    y += 98
    t(L, y, '2  What the evaluators wrote', 80, 780, width=RR-L)
    y += 34
    for n, cap in (('appendix_page_E28', 'Appendix, page E.28. Maize is corn. The table on the next page names the country: Nigeria.'),
                   ('main_report_page_43', 'Main report, page 43. The 19% is in its table on page 39.')):
        with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
            c = c.convert('RGB')
            c = c.resize((RR-L-60, round(c.height*(RR-L-60)/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((L, y, RR, y+c.height+30), fill='#ffffff', outline='#a9a498', width=3)
        im.paste(c, (L+30, y+15))
        y += c.height+30
        t(L, y+74, cap, 70, 520, SEC, width=RR-L)
        y += 108
    d.line((L, y+4, RR, y+4), fill=INK, width=4)

    # 3: the promise and the end
    y += 96
    late = [int(r['dollars committed']) for r in G if r['after the evaluation was public'] == 'yes']
    need((len(late), sum(late)) == (12, 216023650), 'the sum')
    c1, c2, c3 = L, 1240, 2330
    low = []
    for x, wd, head, big, col, under in (
            (c1, 1090, '3  The promise, 2006', '“'+said('promise', 'significantly reducing hunger')+'”', INK, 'The Gates and Rockefeller foundations, announcing AGRA'),
            (c2, 1010, '4  Since the evaluation', f'${sum(late)/1e6:.0f} million more', INK, 'committed by the Gates Foundation, for work across Africa. It says that AGRA had changed its strategy.'),
            (c3, RR-2330, '5  Nov. 2, 2026', '“'+said('not_met', 'These goals were not met')+'”', RUST, 'The Gates Foundation on AGRA’s goals for 2020. It added: “'+said('not_met', 'we share responsibility')+'.”')):
        t(x, y, head, 70, 780, width=wd)
        a = para(x, y+112, big, 104, wd, 620, col, 1.06)
        low.append(para(x, a-2, under, 72, wd, 500, SEC, 1.2, serif=False))
    y = max(low)-28
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+96, 'One survey, in a pandemic year. Nobody was measured before the program, so it can’t prove what caused the food insecurity, or the bigger harvest. Seed and harvest: 1,082 and 1,068 corn growers, none from Niger state. Food: 2,101 farmers. Ghana and Burkina Faso: no clear difference on food. Others funded AGRA, too.', 84, RR-L, 580, INK, 1.2, serif=False)
    y = para(L, y-8, 'Sources: Mathematica, evaluation of AGRA, 2021; Gates Foundation, 2006 and 2026, and its list of grants. The yellow is mine.', 54, RR-L, 480, MUTE, 1.2, serif=False)
    return im.crop((0, 0, W, int(y+2)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
