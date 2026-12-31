"""Draws CARD.png: the money that the foundation committed climbs in five steps; at its end stands what the owner says of the chip.
Heights, widths and dates come from the_steps.tsv and the_dates.tsv, beside this file or in ../tables.  python3 -IB draw_card.py [folder for the picture]"""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, L, R = 3000, 3400, 130, 2870
PAPER, INK, SEC, MUTED, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#9a3e20'
EDGE, TOP, BASE = 2030, 1170, 2890          # right end, top and ground of the stairs
TITLE = ('Bill Gates’s foundation', 'committed ', '$71 million', 'to a birth control microchip.')
UNDER = 'It goes under the skin. The woman holds the remote.'
NOW = ('Today’s version', 'isn’t cleared for', 'human tests')
WHO = 'says its owner, October 2026'
FOOT = ('An older version, with a bone drug, was tested in seven women in 2011. MIT researchers invented the chip, not Gates.',
        'Committed, not all paid. Sources: Gates Foundation; Dare Bioscience, October 30, 2026; MIT News, February 16, 2012.')


def table(name):
    p = next(q for q in (HERE/(name+'.tsv'), HERE.parent/'tables'/(name+'.tsv')) if q.is_file())
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    steps = [(float(r['on the time line']), int(r['committed so far, dollars'])) for r in table('the_steps')]
    end = float(next(r for r in table('the_dates') if r['when'] == 'October 30, 2026')['on the time line'])
    total = steps[-1][1]
    if len(steps) != 5 or round(total/1e6) != 71:
        raise ValueError('the steps')
    im = Image.new('RGB', (W, H), PAPER)
    g = ImageDraw.Draw(im)
    boxes = []

    def text(x, y, s, n, w=450, c=INK, serif=False, right=False):
        f = font(n, w, serif)
        t = Image.new('L', (3400, 500))                       # the ink, not the box, stands on the edge
        ImageDraw.Draw(t).text((100, 300), s, font=f, anchor='ls', fill=255)
        ink = t.point(lambda v: 255*(v > 100)).getbbox()
        x -= ink[2 if right else 0]-100
        b = g.textbbox((x, y), s, font=f, anchor='ls')
        if n < 44 or b[0] < L-20 or b[2] > R+4 or b[3] > H-60:
            raise ValueError(f'out of bounds: {s} {b}')
        if any(b[2] > o[0] and b[0] < o[2] and b[3] > o[1] and b[1] < o[3] for o in boxes):
            raise ValueError('overlap: '+s)
        boxes.append(b)
        g.text((x, y), s, font=f, anchor='ls', fill=c)

    size = 213
    text(L, 290, TITLE[0], size, 640, INK, True)
    text(L, 515, TITLE[1].strip(), size, 640, INK, True)
    text(L+round(g.textlength(TITLE[1], font=font(size, 640, True))), 515, TITLE[2], size, 640, RUST, True)
    text(L, 740, TITLE[3], size, 640, INK, True)
    text(L, 890, UNDER, 76, 450, SEC)

    x_of = lambda year: L+round((year-steps[0][0])/(end-steps[0][0])*(EDGE-L))
    y_of = lambda dollars: BASE-round(dollars/total*(BASE-TOP))
    for i, (when, sofar) in enumerate(steps):
        x, y = x_of(when), y_of(sofar)
        g.rectangle((x, y, (x_of(steps[i+1][0]) if i < 4 else EDGE)-1, BASE-1), fill=RUST)
        text(x, BASE+84, str(int(when)), 54, 500, SEC)
        if i < 4:
            text(x, y-32, f'${sofar/1e6:.1f}', 68, 600, RUST)
    text(EDGE, BASE+84, str(int(end)), 54, 500, SEC, right=True)
    g.rectangle((L, BASE, R, BASE+7), fill=INK)
    x = EDGE+70
    text(x, TOP+96, f'${total/1e6:.0f} million', 132, 640, RUST, True)
    text(x, TOP+190, 'committed', 72, 500, RUST)
    for i, s in enumerate(NOW):
        text(x, BASE-410+i*124, s, 109, 640, INK, True)
    text(x, BASE-68, WHO, 57, 450, SEC)
    text(L, H-170, FOOT[0], 46, 450, MUTED)
    text(L, H-104, FOOT[1], 46, 450, MUTED)
    return im


def pictures():
    """the card and its previews, as build/count.py of the page asks for them"""
    im = draw()
    yield 'CARD.png', im
    for w in (390, 430, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    to = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    draw().save(to/'CARD.png', optimize=True)
