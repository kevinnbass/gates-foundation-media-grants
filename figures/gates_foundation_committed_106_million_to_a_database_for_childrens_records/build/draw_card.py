"""Draws CARD.png and three previews: the boxes of the manual, two sums on one scale, the letter of the state, five days."""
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

    G = table('the_two_grants')
    B = table('the_boxes')
    E = table('the_days')
    M = {r['key']: int(r['dollars']) for r in table('the_limits_of_the_contract')}
    S = {r['key']: r['the words'] for r in table('the_sentences')}
    total = sum(int(r['dollars committed']) for r in G)
    need(total == 106027523 and M['privacy'] == 1000000, 'the sums')
    t(L, 206, 'Gates’s foundation committed $106 million', 196, 600, serif=True, width=RR-L)
    t(L, 400, 'to a database for children’s records', 196, 600, RUST, serif=True, width=RR-L)
    y = para(L, 512, 'It was called inBloom. New York State signed the contract in October 2012 without asking the parents.', 72, RR-L, 500, SEC, 1.24, serif=False)
    d.line((L, y-34, RR, y-34), fill=INK, width=4)

    # 1: the boxes, cut out of the manual, all at one scale
    y = round(y)+62
    t(L, y, '1  It had a box for “Pregnant” and one for “Perpetrator”', 92, 780, width=RR-L)
    y += 36
    CW = 1670
    ends = []
    for x, cuts in ((L, (('What home is like', ('manual_page_51_home',)), ('In a school discipline case', ('manual_page_51_discipline',)))),
                    (RR-CW, (('Why the child left the school', ('manual_page_23',)), ('Who is in the child’s life', ('manual_page_41_a', 'manual_page_41_b')), ('Which disability the child has', ('manual_page_18',))))):
        yy = y
        for cap, files in cuts:
            page = {r['page'] for r in B if r['cut-out'] in files}
            need(len(page) == 1, cap)
            t(x, yy+72, cap, 64, 700, INK)
            t(x+CW, yy+72, 'page '+page.pop(), 58, 520, MUTE, a='r')
            yy += 98
            for n in files:
                with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
                    c = c.convert('RGB').resize((CW-8, round(c.height*(CW-8)/c.width)), Image.Resampling.LANCZOS)
                d.rectangle((x, yy, x+CW, yy+c.height+28), fill='#ffffff', outline='#a9a498', width=3)
                im.paste(c, (x+4, yy+14))
                yy += c.height+28+(14 if n != files[-1] else 0)
            yy += 26
        ends.append(yy)
    y = max(ends)+56
    t(L, y, 'This is what the database had room for, not what New York said it would send.', 76, 680, RUST, width=RR-L)
    y += 44
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: the money, two bars on one scale; the part for closing down in a lighter red
    y += 96
    t(L, y, '2  If inBloom broke privacy law, it would owe the state at most $1 million', 84, 780, width=RR-L)
    y += 40
    X0, X1 = 1290, RR
    for name, v, big, col in (('Committed by Gates’s foundation', total, '$106 million', RUST), ('Most inBloom would owe the state', M['privacy'], '$1 million. Divided by New York’s 2.7 million students: 37 cents.', INK)):
        w = max(3, round((X1-X0)*v/total))
        lines = [name] if d.textlength(name, font=font(64, 640)) < X0-L-40 else [name[:name.index(' for ')], name[name.index(' for ')+1:]]
        for j, s in enumerate(lines):
            t(L, y+84-(len(lines)-1)*34+j*68, s, 64, 640, INK, width=X0-L-40)
        d.rectangle((X0, y+12, X0+w, y+118), fill=RUST if col == RUST else INK)
        if v == total:
            down = int(G[1]['dollars committed'])
            need('wind down' in G[1]["purpose in the foundation's words"] and round(down/1e5) == 187, 'the second grant')
            cut = X1-round((X1-X0)*down/total)
            d.rectangle((cut, y+12, X1, y+118), fill='#d98a6c')
            t(X0+36, y+92, big+' in two grants', 80, 740, PAPER)
            y += 78
            t(X1, y+112, '$18.7 million of it: first to start it up, later to close it down', 62, 660, RUST, a='r', width=X1-X0)
        else:
            t(X0+w+30, y+88, big, 68, 700, INK, width=X1-X0-w-30)
        y += 136
    with Image.open(ROOT/'build/crops/contract_page_15.png') as c:
        c = c.convert('RGB').resize((RR-L-60, round(c.height*(RR-L-60)/c.width)), Image.Resampling.LANCZOS)
    y += 14
    d.rectangle((L, y, RR, y+c.height+24), fill='#ffffff', outline='#a9a498', width=3)
    im.paste(c, (L+30, y+12))
    y += c.height+24+66
    t(L, y, 'New York’s contract, page 15, on breaches of privacy law. The “customer” is the state.', 66, 540, SEC, width=RR-L)
    y += 40
    d.line((L, y, RR, y), fill=INK, width=4)

    # 3: the letter
    y += 96
    t(L, y, '3  New York said that it didn’t need the parents’ consent', 84, 780, width=RR-L)
    y += 34
    with Image.open(ROOT/'build/crops/letter_page_4.png') as c:
        c = c.convert('RGB').resize((RR-L-60, round(c.height*(RR-L-60)/c.width)), Image.Resampling.LANCZOS)
    d.rectangle((L, y, RR, y+c.height+24), fill='#ffffff', outline='#a9a498', width=3)
    im.paste(c, (L+30, y+12))
    y += c.height+24+66
    t(L, y, 'New York’s education department to the lawyers of three parent and school groups, October 24, 2012, page 4', 66, 540, SEC, width=RR-L)
    y += 40
    d.line((L, y, RR, y), fill=INK, width=4)

    # 4: the end
    y += 96
    t(L, y, '4  The parents lost in court. 54 days later they had a law.', 84, 780, GREEN, width=RR-L)
    need((int(E[3]['days since the ruling']), len(E)) == (54, 5), 'the days')
    low = []
    for i, r in enumerate(E):
        x = L+round(i*(RR-L)/5)
        won = i >= 3
        if i:
            d.line((x-34, y+44, x-34, y+196), fill=RULE, width=4)
        t(x, y+96, r['on the card, day'], 62, 760, GREEN if won else INK, width=600)
        low.append(para(x, y+172, r['on the card, words'], 60, 610, 540, INK, 1.2, serif=False))
    y = max(low)-20
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+90, 'No document I have shows a real child marked “Pregnant” or “Perpetrator”, or that the names of New York’s children went in. The state promised not to sell the data. A judge found the deal lawful. Carnegie helped to pay. Committed doesn’t mean paid.', 80, RR-L, 580, INK, 1.24, serif=False)
    y = para(L, y+2, 'Sources: inBloom’s manual; contract; state’s letter; Gates Foundation’s grants; Data & Society; Education Week; New York law. Yellow added.', 52, RR-L, 480, MUTE, 1.24, serif=False)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
