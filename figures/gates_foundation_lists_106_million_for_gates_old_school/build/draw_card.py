"""Draws CARD.png and three previews from the tables: all 18 commitments to Lakeside, and two passages by Bill Gates."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RUST, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#b23a14', '#d9a187', '#ffe27a'
MONTH = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def money(n):
    return f'${n/1e6:g} million' if n >= 1e6 else f'${n:,}'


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=False, mark=()):
        """a paragraph; the words between two | are set on yellow"""
        f, sp, lines, line, on = font(size, w, serif), d.textlength(' ', font=font(size, w, serif)), [], [], False
        need(size >= 40, 'too small: '+s)
        for z in s.split():
            if z.startswith('|'):
                on, z = True, z[1:]
            off = '|' in z
            z = z.replace('|', '')
            if line and d.textlength(' '.join([q for q, _ in line]+[z]), font=f) > width:
                lines.append(line)
                line = []
            line.append((z, on))
            on = on and not off
        for line in lines+[line]:
            cx = x
            for i, (z, m) in enumerate(line):
                n = d.textlength(z, font=f)
                if m:
                    d.rectangle((cx-8, y-size*.80, cx+n+(sp+8 if i+1 < len(line) and line[i+1][1] else 8), y+size*.25), fill=MARK)
                cx += n+sp
            cx = x
            for z, m in line:
                d.text((cx, y), z, fill=c, font=f, anchor='ls')
                cx += d.textlength(z, font=f)+sp
            y += size*lh
        return y

    G = table('lakeside_commitments')
    q = {r['key']: r['the words'] for r in table('what_they_wrote')}
    pupils = {r['grade']: int(r['students 2026-27']) for r in table('students')}['all']
    n = [int(r['dollars']) for r in G]
    need(len(G) == 18 and sum(n) == 106242022 and sum(sorted(n)[-3:]) == 95000000 and pupils == 899, 'the sums')
    # one line a commitment; small ones of one size in a row share a line, with a bar for each
    lines = []
    for r in G:
        if lines and int(r['dollars']) < 100000 and lines[-1][0]['dollars'] == r['dollars']:
            lines[-1].append(r)
        else:
            lines.append([r])
    need(sum(len(z) for z in lines) == 18 and len(lines) == 12, 'the lines')

    t(L, 214, 'The Gates Foundation lists $106.2 million', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'for Gates’s old school', 206, 600, RUST, serif=True, width=RR-L)
    y = para(L, 530, f'Lakeside is a private school in Seattle with {pupils} students. The foundation’s list has {len(G)} commitments to it since June 1995. A capital campaign is a big fundraising drive.', 82, RR-L, 540, SEC, 1.24)
    d.line((L, y-50, RR, y-50), fill=INK, width=4)

    y += 2
    x0, unit = 740, (RR-740-740)/40e6
    for z in lines:
        r, v = z[0], int(z[0]['dollars'])
        major = r['what for'] in ('capital campaign', 'STEM building')
        large = v >= 25e6
        h = 252 if large else 170 if major else 124
        yy, mm = r['month'].split('-')
        when = f'{MONTH[int(mm)-1]} {yy}' if len(z) == 1 else f"{yy} to {z[-1]['month'][:4]}"
        mid = y+h/2
        t(L, mid+(38 if major else 31), when, 104 if major else 88, 700 if major else 520, INK if major else SEC)
        pad = 12 if major else 20
        x = x0
        for _ in z:
            end = x+max(10, round(v*unit))
            d.rectangle((x, y+pad, end, y+h-pad), fill=RUST if major else SAND)
            x = end+16
        if large:
            t(end+40, mid+48, money(v), 136, 640, RUST, serif=True, width=RR-end-40)
            t(x0+44, mid+38, {'capital campaign': 'a capital campaign', 'STEM building': 'a science and tech building'}[r['what for']], 108, 640, PAPER, width=end-x0-80)
        elif major:
            x = end+40
            x += t(x, mid+44, f'${v/1e6:.1f} million', 122, 640, RUST, serif=True)+36
            t(x, mid+38, 'a capital campaign', 100, 640)
        else:
            x = end+34
            x += t(x, mid+31, ('' if len(z) == 1 else {2: 'two times ', 6: 'six times '}[len(z)])+money(v), 90, 700)+34
            what = list(dict.fromkeys(k['what for'] for k in z))
            t(x, mid+31, ', '.join(what), 88, 480, SEC, width=RR-x)
        y += h
    y += 36
    d.line((L, y, RR, y), fill=INK, width=4)

    y += 130
    a, gap = (RR-L-140)//2, 140
    xx = L+a+gap
    top = y
    t(L, y, '2005: His plan for other schools', 101, 760, width=a)
    t(xx, y, '2009: How it went in other schools', 101, 760, width=a)
    t(L, y+104, 'Bill Gates at Lakeside, in the month of the $40 million', 71, 520, SEC, width=a)
    t(xx, y+104, 'His letter on high schools his foundation funded', 71, 520, SEC, width=a)
    one, two = q['2005_bring'].split('. ', 1)
    need(two.startswith('Through our foundation, we’re now trying to bring these core principles to public schools'), 'the words of 2005')
    cut = 'While we were pleased with these improvements, we are trying to raise college-ready graduation rates, and in most cases, we fell short.'
    need(cut in q['2009_short'], 'the words of 2009')
    y1 = para(L, y+216, '“'+two.replace('bring these', '|bring these').replace('to public schools across the country.', 'to public schools| across the country.')+'”', 94, a, 520, INK, 1.2, serif=True)
    y2 = para(xx, y+216, '“'+cut.replace('in most cases, we fell short.', '|in most cases, we fell short.|')+'”', 94, a, 520, INK, 1.2, serif=True)
    y1 = para(L, y1+16, '“These” are rigor, relevance and relationships, which he said made Lakeside extraordinary.', 74, a, 520, SEC, 1.24)
    y2 = para(xx, y2+16, '“These improvements” are better attendance and graduation at many schools.', 74, a, 520, SEC, 1.24)
    y = max(y1, y2)-30
    d.line((L+a+gap//2, top-90, L+a+gap//2, y-34), fill='#bdb6a6', width=4)
    d.line((L, y, RR, y), fill=INK, width=4)

    y = para(L, y+100, 'Committed is not always paid. By 2009 the foundation had made over $2 billion in grants for better high schools, and in New York the small schools it helped fund raised graduation. Lakeside and a smaller sister school report aid for about 30% of their students. Lakeside runs a summer program for public school children.', 78, RR-L, 520, SEC, 1.22)
    y = para(L, y+4, 'Sources: Gates Foundation’s list of Dec. 15, 2026, with earlier Gates family foundations; Washington State Board of Education; Lakeside’s tax return to June 2026; MDRC, 2014. The yellow is mine.', 62, RR-L, 480, MUTE, 1.22)
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
