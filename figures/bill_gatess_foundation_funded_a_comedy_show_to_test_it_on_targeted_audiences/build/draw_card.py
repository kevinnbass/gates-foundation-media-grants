"""Draws CARD.png and two previews: the words of the document(s), large, the key words on yellow. Words and sums come from the tables."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 120, 2880
PAPER, INK, SEC, MUTE, RULE, YELLOW = '#faf9f5', '#141413', '#4a4843', '#6d6960', '#a39c8d', '#ffe27a'
TITLE, TSIZE = ('The comedy show was a test.', 'Bill Gates’s foundation funded it.'), 180
UNDER = 'Stand Up Planet, 2014, a comedy show hosted by Hasan Minhaj. $1,434,258 committed.'
PASSAGES = (
    ('What the grant says it was for, October 2012', 'grant', 118, ('to test the effectiveness of an entertainment format', 'among targeted audiences')),
    ('What happened when Americans watched it, a study of 2017', 'study_result', 92, ('support for government aid',)))
FOOT = ('“Both”: the comedy and a somber documentary. The comedy did better on awareness, knowledge and planned actions. The show’s press release named the foundation as its funder.',
        'Gates Foundation, grant OPP1064842; Journal of Communication, summary. Words set in our type, marks ours.')


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(n, w=500, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    im = Image.new('RGB', (W, 3600), PAPER)
    d = ImageDraw.Draw(im)
    said = {r['key']: r['exact words'] for r in table('the_words')}

    def wrap(s, f, width):
        lines, line = [], ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return lines+[line]

    def text(y, s, n, w=500, c=INK, serif=False, gap=1.3):
        need(n >= 44, 'too small')
        for line in wrap(s, font(n, w, serif), R-L):
            d.text((L, y), line, fill=c, font=font(n, w, serif), anchor='ls')
            y += round(n*gap)
        return y

    def passage(y, s, n, marks):
        """the exact words in a thin frame; the words of marks stand on yellow"""
        f, lh, on = font(n, 480), round(n*1.42), set()
        for m in marks:
            a = s.find(m)
            need(a >= 0 and s.find(m, a+1) < 0, 'mark: '+m)
            on |= set(range(a, a+len(m)))
        lines = wrap(s, f, R-L-120)
        h = len(lines)*lh+90
        d.rectangle((L, y, R, y+h), fill='#ffffff', outline=RULE, width=4)
        by, at = y+45+round(n*1.03), 0
        for line in lines:
            i = s.index(line, at)
            at = i+len(line)
            j = i
            while j < at:
                k = j
                while k < at and (k in on) == (j in on):
                    k += 1
                if j in on and s[j:k].strip():
                    a, b = [L+60+d.textlength(s[i:z], font=f) for z in (j, k)]
                    d.rectangle((a-8, by-n*.94, b+8, by+n*.34), fill=YELLOW)
                j = k
            d.text((L+60, by), line, fill=INK, font=f, anchor='ls')
            by += lh
        return y+h

    y = 250
    for s in TITLE:
        need(len(wrap(s, font(TSIZE, 620, True), R-L)) == 1, 'title line too long')
        y = text(y, s, TSIZE, 620, serif=True, gap=1.1)
    y = text(y-50, UNDER, 68, 480, SEC)
    y += 70
    for label, key, size, marks in PASSAGES:
        y = text(y, label, 62, 680)-34
        y = passage(y, said[key], size, marks)+130
    y -= 20
    for s in FOOT:
        y = text(y, s, 50, 450, MUTE, gap=1.36)
    h = y+30
    need(h <= W*1.2, 'too tall '+str(h))
    return im.crop((0, 0, W, h))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, i in pictures():
        i.save(ROOT/n)
        print(n, i.size)
