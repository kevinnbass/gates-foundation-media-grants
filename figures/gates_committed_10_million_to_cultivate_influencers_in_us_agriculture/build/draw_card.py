"""Draws CARD.png and three previews: the purpose cut out of a grant page of the Gates Foundation, all eight grants to the group, and its tax return."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, PALE, PINK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#c9c1b0', '#f6ddd4'
FILES = {'serif': 'newsreader.woff2', 'sans': 'inter.woff2', 'form': 'LiberationSans-Regular.ttf'}
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
# the words of each purpose that stand on the card
SAY = {'OPP1086614': 'to build a new rural U.S. constituency of champions',
       'INV-010229': 'to foster a greater United States commitment to reducing global food and nutrition insecurity',
       'INV-010303': 'to cultivate influencers in U.S. agriculture',
       'INV-004327': 'educational events with key policymakers',
       'INV-038123': 'To cultivate influencers in U.S. agriculture',
       'INV-081299': 'To build support for US foreign assistance',
       'INV-071353': 'To cultivate influencers in U.S. agriculture',
       'INV-111314': 'To engage United States agricultural champions […] for smallholder farmers in lower-income countries'}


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

    def even(s, f, width):
        """the same number of lines, about equally long"""
        n = len(wrap(s, f, width))
        while n > 1 and len(wrap(s, f, width-20)) == n:
            width -= 20
        return wrap(s, f, width)

    G = table('the_eight_grants')
    q = {r['key']: r['exact words'] for r in table('quotations')}
    strong = [r for r in G if r['cultivate influencers'] == 'yes']
    three, eight = [sum(int(r['dollars committed']) for r in h) for h in (strong, G)]
    need(len(G) == 8 and len(strong) == 3, 'eight grants, three with the words')

    t(L, 204, f'Gates committed ${three/1e6:.1f} million', 214, 600, face='serif', width=RR-L)
    t(L, 408, 'to “cultivate influencers” in U.S. agriculture', 214, 600, RUST, face='serif', width=RR-L)
    t(L, 520, 'Bill Gates’s foundation and the Farm Journal Foundation in Washington, which takes American farmers to Congress.', 60, 450, SEC, width=RR-L)
    d.line((L, 566, RR, 566), fill=INK, width=4)

    t(L, 662, '1  What the money is for, cut out of the Gates Foundation’s own page', 66, 780, width=RR-L)
    y, x2 = 704, 2620
    with Image.open(ROOT/'build/crops/purpose_2018.png') as z:
        z = z.convert('RGB')
        k = (x2-L-80)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    h = z.height+72
    d.rectangle((L, y, x2, y+h), fill='#bdb6a6')
    d.rectangle((L+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
    im.paste(z, (L+40, y+36))
    x = x2+80
    t(x-8, y+270, f'${three/1e6:.1f}', 330, 600, RUST, face='serif', width=RR-x)
    t(x, y+445, 'million', 180, 600, RUST, face='serif')
    t(x, y+565, 'in the three grants', 64, 650, width=RR-x)
    t(x, y+647, 'with these words:', 64, 650, width=RR-x)
    t(x, y+729, ', '.join(r['committed in'][:4] for r in strong[:2])+' and '+strong[2]['committed in'][:4], 64, 650, width=RR-x)
    y += h+66
    t(L, y, 'The grant of November 2018. The marks are ours. A policymaker is, for example, a member of Congress.', 52, 450, MUTE, width=RR-L)
    y += 52
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, f'2  Eight grants to the same group since 2013: ${eight/1e6:.1f} million', 80, 780, width=RR-L)
    y += 128
    xa, xb, full, xq = 440, 480, 780, 1690
    top = max(int(r['dollars committed']) for r in G)
    step, y0 = 164, y
    for r in G:
        on = r in strong
        yy, mm = r['committed in'].split('-')
        c = y+step//2
        if on:
            d.rectangle((L, y+5, RR, y+step-5), fill=PINK)
        t(L+20, c+20, MONTHS[int(mm)-1]+' '+yy, 56, 700 if on else 550, RUST if on else SEC)
        w = max(6, round(full*int(r['dollars committed'])/top))
        d.rectangle((xb, c-40, xb+w, c+40), fill=RUST if on else PALE)
        t(xb+w+24, c+22, f"${int(r['dollars committed']):,}", 60, 750, RUST if on else INK)
        s = SAY[r['grant']]
        need(all(x in r['exact purpose'] for x in s.split(' […] ')), 'not in the purpose: '+s)
        f = font(74 if on else 62, 560 if on else 470, 'serif')
        lines = even('“'+s+'”', f, RR-xq-20)
        need(len(lines) < 3, 'three lines: '+s)
        for i, line in enumerate(lines):
            d.text((xq, c+20+(i-(len(lines)-1)/2)*68), line, fill=INK, font=f, anchor='ls')
        y += step
    y += 30
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, '3  Who goes to Washington, by the group’s tax return for 2025', 80, 780, width=RR-L)
    y += 140
    ROWS = ((q['25'], '25', 'farmers'), (q['80'], '80', 'meetings in Washington'), (q['partner'], '', ''))
    f = font(78, face='form')
    y1 = y
    x3 = 2500
    lines = [(s, i) for i, (z, _, _) in enumerate(ROWS) for s in even(z, f, x3-L-100)]
    h = len(lines)*98+2*24+84
    d.rectangle((L, y, x3, y+h), fill='#bdb6a6')
    d.rectangle((L+3, y+3, x3-3, y+h-3), fill='#ffffff')
    yy, last = y+106, 0
    for s, i in lines:
        if i != last:
            yy += 24
            last = i
        if i == 2:
            n = d.textlength(s, font=f)
            d.rectangle((L+42, yy-72, L+50+n+8, yy+20), fill=PINK)
            d.rectangle((L+42, yy+20, L+50+n+8, yy+24), fill=RUST)
        d.text((L+50, yy), s, fill=INK, font=f, anchor='ls')
        yy += 98
    x = x3+80
    n = t(x, y1+h//2-30, ROWS[0][1], 230, 600, RUST, face='serif')
    t(x+n+30, y1+h//2-30, 'farmers', 76, 700, width=RR-x-n-30)
    n = t(x, y1+h//2+200, ROWS[1][1], 230, 600, RUST, face='serif')
    t(x+n+30, y1+h//2+130, 'meetings in', 76, 700, width=RR-x-n-30)
    t(x+n+30, y1+h//2+212, 'Washington', 76, 700, width=RR-x-n-30)
    y += h+60
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('The farmers believe in it. In 2022 they asked for more public money for farm research, at universities and public laboratories, too.', 650, INK),
                       ('Committed is not paid. Other donors pay the group, too, and Gates’s logo is in its yearly report, with theirs.', 450, SEC),
                       ('The group’s tax returns for 2022, 2023, 2024 and 2025 all print the same 25 and 80.', 450, SEC),
                       ('Sources: the Gates Foundation’s list of its grants, Dec. 15, 2026; tax return of the Farm Journal Agricultural Foundation, its words set in type by us.', 450, MUTE)):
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
