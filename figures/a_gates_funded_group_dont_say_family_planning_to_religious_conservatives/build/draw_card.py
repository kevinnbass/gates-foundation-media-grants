"""Draws CARD.png and three previews: the advice cut out of the report, the two grants, how four phrases did, and what to say instead."""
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

    P = {r['phrase']: int(r['white negative %']) for r in table('what_was_counted')}
    everyone = {r['phrase']: r['all negative %'] for r in table('what_was_counted')}
    Q = {r['what']: r['exact words'] for r in table('quotations')}
    G = [int(r['committed'].strip('$').replace(',', '')) for r in table('grants')]
    X = {r['answer']: r['all %'] for r in table('explained')}
    need(len(P) == 4 and len(G) == 2, 'the tables')

    def said(key, words):
        need(words in Q[key], 'not in the document: '+words)
        return '“'+words.replace('“', '‘').replace('”', '’')+'”'

    def crop(name, x, y):
        y = round(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            z = z.resize((RR-x-46, round(z.height*(RR-x-46)/z.width)), Image.Resampling.LANCZOS)
        h = z.height+36
        d.rectangle((x, y, RR, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, RR-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+23, y+18))
        return y+h

    t(L, 200, 'Gates-funded group:', 206, 600, serif=True)
    t(L, 408, 'don’t say “family planning”', 206, 600, serif=True)
    t(L, 616, 'to religious conservatives', 206, 600, RUST, serif=True)
    t(L, 722, 'Hope Through Healing Hands in Nashville tested words on 1,000 Americans who are conservative and religious, in January 2016.', 58, 450, SEC, width=RR-L)
    d.line((L, 764, RR, 764), fill=INK, width=4)
    t(L, 856, '1  The advice, cut out of its report of May 2016', 66, 780)
    y = crop('should_not_be_used.png', L, 894)
    z = t(L, y+196, f'${sum(G):,}', 190, 700, serif=True)
    x = L+z+60
    t(x, y+108, 'is what the Gates Foundation committed to the group in two grants, 2013 and 2015.', 56, 600, width=RR-x)
    t(x, y+184, 'The test of 2016 had the support of another donor, Capital for Good.', 56, 450, SEC, width=RR-x)
    y += 262
    d.line((L, y, RR, y), fill=INK, width=4)
    x2, w1 = 1880, 1620
    top = y
    t(L, y+92, '2  How many disliked each phrase', 66, 780, width=w1)
    t(L, y+160, 'Share with a negative reaction, among the 816 white people asked', 48, 450, SEC, width=w1)
    y += 186
    for k, v in P.items():
        bad = 'family planning' in k
        t(L, y+62, k[0].upper()+k[1:], 58, 600, RUST if bad else INK, width=w1)
        d.rectangle((L, y+86, L+v*32, y+186), fill=RUST if bad else BLUE)
        t(L+v*32+22, y+170, f'{v}%', 96, 780, RUST if bad else BLUE)
        y += 222
    t(L, y+54, f'Among all 1,000, “family planning” had {everyone["family planning"]}%.', 48, 450, SEC, width=w1)
    low = y+90
    y = top
    t(x2, y+92, '3  What to say instead, in four steps', 66, 780, width=w1)
    y += 172
    for n, (head, key, words) in enumerate((('Foreign aid is small', 'step 1', 'less than 1% of the budget'),
                                            ('Talk about the poor', 'step 2', 'populations who live on less than $1 a day'),
                                            ('It saves lives', 'step 3', 'saves lives of mothers and newborns and children worldwide'),
                                            ('Faith, and scripture', 'step 4', 'Our Christian faith calls us to serve others')), 1):
        t(x2, y+42, f'{n}. {head}', 54, 700, RUST)
        y = para(x2, y+116, said(key, words), 66, w1, 480, lh=1.14)-8
    t(x2, y+40, 'The aim', 54, 700, RUST)
    y = para(x2, y+114, said('the aim', 'increased U.S. governmental funding and access to contraceptives'), 66, w1, 480, lh=1.14, mark='increased U.S. governmental funding'.replace('increased', '“increased'))
    y = max(low, y)
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, '4  In 2017 it made a page of Do’s and Don’ts for food aid, too', 66, 780)
    y = crop('unborn_children.png', L, y+126)+40
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in ((f'Asked about “international family planning” with an explanation that rules out abortion, {X["somewhat or strongly support"]}% were for it. US law keeps abortion out of the program.', SEC),
                   ('The people behind it aren’t strangers to the right: the chairman is Bill Frist, who led the Republicans in the Senate. The page on food aid had another donor, too.', SEC),
                   ('Sources: Hope Through Healing Hands, report of May 2016, page of September 2017, page of research briefs; Gates Foundation, grant pages. The marks are ours.', MUTE)):
        y += 64
        t(L, y, s, 48, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
