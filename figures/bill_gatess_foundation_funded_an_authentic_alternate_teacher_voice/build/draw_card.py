"""Draws CARD.png and three previews: the purpose cut out of a grant page of the Gates Foundation, the 13 later grants, and a sentence of Education Week."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RUST, PALE, PINK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#b23a14', '#c9c1b0', '#f6ddd4'
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
# the words of each purpose that stand on the card
SAY = {'OPP1033887': 'to ensure that the voice of classroom teachers is included',
       'OPP1089892': 'teachers to be leaders in policy development',
       'OPP1155289': 'forward-thinking teachers as leaders in the movement',
       'INV-008994': "to grow E4E's membership […] testing strategies for moving new advocates up the ladder of engagement",
       'INV-021637': 'for general operating support',
       'INV-027946': 'communications project support',
       'INV-041832': 'to provide general operating support',
       'INV-059353': 'educational advances and teacher voice in New York City',
       'INV-071424': 'teacher engagement in New York City mathematics',
       'INV-073638': 'teacher feedback on the implementation of […] curriculum',
       'INV-085142': 'the ongoing incorporation of teacher voice',
       'INV-087661': 'math learning and instruction',
       'INV-110213': 'high-quality K–12 math instruction in New York City'}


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

    def t(x, y, s, size=54, w=550, c=INK, serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor='ls')
        return d.textlength(s, font=font(size, w, serif))

    def wrap(s, f, width):
        lines, line = [], ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return lines+[line]

    def crop(name, y, x2, pad):
        with Image.open(ROOT/'build/crops'/(name+'.png')) as z:
            z = z.convert('RGB')
        k = (x2-L-2*pad)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+2*pad-10
        d.rectangle((L, y, x2, y+h), fill='#bdb6a6')
        d.rectangle((L+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (L+pad, y+pad-5))
        return h

    fourteen = table('the_fourteen_grants')
    first, G = fourteen[0], fourteen[1:]
    unions = table('the_unions_charities')
    usd = lambda r: int(r['dollars committed'])
    more, both = sum(map(usd, G)), sum(map(usd, unions))
    need(len(G) == 13 and len(unions) == 18 and 'alternate teacher voice' in first['exact purpose'], 'the grants')

    t(L, 204, 'Bill Gates’s foundation funded', 214, 600, serif=True, width=RR-L)
    t(L, 408, '“an authentic, alternate teacher voice”', 214, 600, RUST, serif=True, width=RR-L)
    t(L, 520, 'The voice is a teachers’ group from New York: Educators for Excellence, also written Educators 4 Excellence or E4E.', 60, 450, SEC, width=RR-L)
    d.line((L, 566, RR, 566), fill=INK, width=4)

    t(L, 666, '1  What the money was for, cut out of the foundation’s page on the grant', 72, 780, width=RR-L)
    y, x2 = 708, 2440
    h = crop('purpose', y, x2, 40)
    x = x2+80
    t(x-6, y+h//2-40, f'${usd(first):,}', 290, 600, RUST, serif=True, width=RR-x)
    t(x, y+h//2+66, 'committed in November 2010', 74, 650, width=RR-x)
    t(x, y+h//2+160, 'to the Education Equality Project,', 56, 450, SEC, width=RR-x)
    t(x, y+h//2+234, 'for this project', 56, 450, SEC, width=RR-x)
    y += h+52
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, f'2  Then the group got 13 more grants: ${more/1e6:.1f} million', 80, 780, width=RR-L)
    y += 124
    xb, full, xq = 470, 800, 1740
    top = max(map(usd, G))
    for r in G:
        on = r['grant'] == 'INV-008994'
        step = 178 if on else 110
        yy, mm = r['committed in'].split('-')
        c = y+step//2
        if on:
            d.rectangle((L, y+5, RR, y+step-5), fill=PINK)
        t(L+20, c+20, MONTHS[int(mm)-1]+' '+yy, 56, 700 if on else 550, RUST if on else SEC)
        w = max(6, round(full*usd(r)/top))
        d.rectangle((xb, c-32, xb+w, c+32), fill=RUST if on else PALE)
        t(xb+w+24, c+22, f'${usd(r):,}', 60, 750, RUST if on else INK)
        s = SAY[r['grant']]
        need(all(z in r['exact purpose'] for z in s.split(' […] ')), 'not in the purpose: '+s)
        f = font(70 if on else 64, 560 if on else 470, True)
        lines = wrap('“'+s.replace("'", '’')+'”', f, RR-xq-20)
        need(len(lines) == (2 if on else 1), 'lines: '+s)
        for i, line in enumerate(lines):
            d.text((xq, c+20+(i-(len(lines)-1)/2)*74), line, fill=INK, font=f, anchor='ls')
        y += step
    y += 26
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, '3  What the voice was good for, cut out of Education Week, November 2013', 80, 780, width=RR-L)
    y += 140
    y += crop('test_scores', y, RR, 40)+66
    t(L, y, 'The sentence goes on: teachers in another group with Gates money didn’t want evaluations “based heavily on test scores”.', 54, 450, SEC, width=RR-L)
    y += 46
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in ((f'Teachers founded the group. Gates’s foundation gave to the charities of the two big teachers’ unions, too: {len(unions)} grants, ${both/1e6:.1f} million.', 650, INK),
                       ('The grant doesn’t say what the voice is an alternate to. The sums are committed, not paid. Education Week gets Gates money, too.', 450, SEC),
                       ('Sources: the Gates Foundation’s pages on its grants and its whole list, 42,864 grants as of Dec. 15, 2026; Education Week, Nov. 6, 2013. The marks are ours.', 450, MUTE)):
        y += 76
        t(L, y, s, 56, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
