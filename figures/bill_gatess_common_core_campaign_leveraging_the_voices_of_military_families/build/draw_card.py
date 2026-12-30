"""Draws CARD.png and three previews: the purpose cut out of a grant page of the Gates Foundation, four grants on military families, and one row of its tax return."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, PINK, YELL, GOLD = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f6d8cd', '#f8e6ab', '#c79a10'
FILES = {'serif': 'newsreader.woff2', 'sans': 'inter.woff2', 'form': 'LiberationSans-Regular.ttf'}
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, face='sans'):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/FILES[face]), s)
    if face != 'form':
        f.set_variation_by_axes([w, 48] if face == 'serif' else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', face='sans', width=None):
        while width and d.textlength(s, font=font(size, w, face)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, face), anchor=a+'s')
        return d.textlength(s, font=font(size, w, face))

    def wrap(s, f, width):
        lines, line = [], ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return lines+[line]

    def marked(x, y, s, size, width, lh, marks):
        """the words in lines no wider than width; the words of marks stand on color"""
        f, on = font(size, 480, 'serif'), {}
        for words, *look in marks:
            a = s.find(words)
            need(a >= 0 and s.find(words, a+1) < 0, 'mark: '+words)
            on.update({i: look for i in range(a, a+len(words))})
        at = 0
        for line in wrap(s, f, width):
            i = s.index(line, at)
            at = i+len(line)
            j = i
            while j < at:
                k = j
                while k < at and on.get(k) == on.get(j):
                    k += 1
                if j in on:
                    x1, x2 = [x+d.textlength(s[i:z], font=f) for z in (j, k)]
                    d.rectangle((x1-6, y-size*.82, x2+6, y+size*.28), fill=on[j][0])
                    d.rectangle((x1-6, y+size*.28, x2+6, y+size*.28+4), fill=on[j][1])
                j = k
            d.text((x, y), line, fill=INK, font=f, anchor='ls')
            y += lh
        return y

    G = [r for r in table('six_grants_to_two_groups') if r['military families in it'] == 'yes']
    q = {r['key']: r['exact words'] for r in table('quotations')}
    c = {r['what']: r for r in table('counted_in_the_whole_list')}
    total = sum(int(r['dollars committed']) for r in G)
    need(len(G) == 4 and [r['Common Core in it'] for r in G] == ['yes', 'yes', 'yes', 'no'], 'four grants, three with Common Core')
    money = lambda r: f"${int(r['dollars committed']):,}"

    t(L, 204, 'Bill Gates’s Common Core campaign:', 214, 600, face='serif', width=RR-L)
    t(L, 396, '“leveraging the voices” of military families', 214, 600, RUST, face='serif', width=RR-L)
    t(L, 508, f'Four grants of his foundation to two groups for military families, 2011 to 2017: ${total/1e6:.1f} million committed.', 60, 450, SEC, width=RR-L)
    d.line((L, 554, RR, 554), fill=INK, width=4)

    t(L, 650, '1  How you run a campaign for the Common Core, cut out of the Gates Foundation’s page', 66, 780, width=RR-L)
    y, x2 = 692, 2560
    with Image.open(ROOT/'build/crops/purpose_2011.png') as z:
        z = z.convert('RGB')
        k = (x2-L-80)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    h = z.height+72
    d.rectangle((L, y, x2, y+h), fill='#bdb6a6')
    d.rectangle((L+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
    im.paste(z, (L+40, y+36))
    x = x2+80
    t(x-8, y+350, money(G[0]), 250, 600, RUST, face='serif', width=RR-x+8)
    for i, s in enumerate(('November 2011, to the', 'Military Child Education', 'Coalition in Texas')):
        t(x, y+485+i*82, s, 64, 650, width=RR-x)
    y += h+66
    t(L, y, 'The Common Core is a set of math and English standards for schools. The marks are ours: yellow for the Common Core, red for the families.', 52, 450, MUTE, width=RR-L)
    y += 50
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, f'2  Four grants, ${total/1e6:.1f} million. The last one doesn’t say Common Core anymore.', 80, 780, width=RR-L)
    y += 176
    red, gold = (PINK, RUST), (YELL, GOLD)
    SAY = ((('Common Core State Standards', *gold), ('leveraging the voices and actions of its network of military families', *red)),
           (('Common Core State Standards', *gold), ('engaging military leaders and families', *red)),
           (('Common Core', *gold), ('leveraging the voices and actions of its military-connected network', *red)),
           (('mobilize and elevate the military family voice', *red),))
    MON = {'2011-11': 'Nov. 2011', '2013-10': 'Oct. 2013', '2015-10': 'Oct. 2015', '2017-09': 'Sept. 2017'}
    top, xq, full = max(int(r['dollars committed']) for r in G), 1330, 1100
    f = font(68, 480, 'serif')
    for n, (r, marks) in enumerate(zip(G, SAY)):
        s = '“'+r['exact purpose']+'”'
        lines = len(wrap(s, f, RR-xq))
        need(lines <= 4, 'too many lines')
        h = max(270, lines*88+34)
        t(L, y+62, MON[r['committed in']], 60, 700)
        t(L+full, y+66, money(r), 88, 650, RUST, a='r', face='serif')
        d.rectangle((L, y+92, L+full, y+142), fill=RULE)
        d.rectangle((L, y+92, L+round(full*int(r['dollars committed'])/top), y+142), fill=RUST)
        t(L, y+204, r['to'].replace('The ', '').replace(', Inc.', ''), 52, 550, SEC, width=full)
        marked(xq, y+66+(h-34-lines*88)/2, s, 68, RR-xq, 88, marks)
        y += h
        if n < 3:
            d.line((L, y-8, RR, y-8), fill=RULE, width=3)
            y += 30
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, '3  Where the last grant is in the foundation’s tax return for 2017', 80, 780, width=RR-L)
    y += 136
    f, x3 = font(80, face='form'), 2560
    LINES = ('NATIONAL MILITARY FAMILY ASSN',)+tuple(wrap(q['label'], f, x3-L-100))
    h = len(LINES)*100+64
    d.rectangle((L, y, x3, y+h), fill='#bdb6a6')
    d.rectangle((L+3, y+3, x3-3, y+h-3), fill='#ffffff')
    for i, s in enumerate(LINES):
        d.text((L+50, y+106+i*100), s, fill=INK, font=f, anchor='ls')
    x = x3+80
    t(x-8, y+190, money(G[3]), 250, 600, RUST, face='serif', width=RR-x+8)
    t(x, y+290, f"{c['payments under the label']['grants']} payments that year", 60, 600, width=RR-x)
    t(x, y+290+70, 'have this label', 60, 600, width=RR-x)
    y += max(h, 372)+50
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('There’s a real case for it: military families move six to nine times in a child’s school years, and common standards would make that easier.', 650, INK),
                       ('In December 2013 the coalition said in public that it was “teaming with” Gates and would “advocate” for the Common Core.', 450, SEC),
                       (f'Committed is not paid. {int(c['leverage']['grants']):,} grants on the list say “leverage” or “leveraging”. Two more to the coalition aren’t about families’ voices.', 450, SEC),
                       ('Sources: Gates Foundation, list of its grants, Dec. 15, 2026, and tax return for 2017, its words set in type by us; Military Times, March 25, 2016.', 450, MUTE)):
        y += 74
        t(L, y, s, 54, wt, col, width=RR-L)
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
