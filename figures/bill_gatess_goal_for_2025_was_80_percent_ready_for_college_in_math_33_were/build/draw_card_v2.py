"""draw_card_v2.py CARD__v2.png: the goal between two tests. Draws crops/letter_2009_goal.png and, from tables/goal_and_test.tsv, three bars each for math and reading on one scale from 0 to 100 percent."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
from bigcard import font, W, L, R, PAPER, INK, SEC, RULE, RUST, YELLOW, GRAY
from draw_card import MARKS
TITLE = ["Bill Gates's goal: 80 percent.", "It was 40. *Now it's 33.*"]
SUB = ['High school seniors ready for college math. Gates wrote the goal in 2009, for all of America.']
FOOT = ['A test shows where students stand, not why. The line for "ready" was set later; the federal statistics center worked out math for 2009',
        "with the same line. Reading for 2009 is the share at \"proficient\", the same score. Sources: Bill Gates, Annual Letter 2009 (the yellow is",
        'ours); Education Next, April 9, 2015; Nation\'s Report Card, 2009; National Assessment Governing Board, September 9, 2025.']


def data():
    with (ROOT/'tables/goal_and_test.tsv').open(encoding='utf-8', newline='') as f:
        T = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return {(k, r['class_or_year']): int(r['percent']) for r in T for k in ('math', 'reading', 'goal') if k in r['what'].lower()}


def curl(s):
    s = s.replace("'", '\u2019')
    while '"' in s:
        s = s.replace('"', '\u201c', 1).replace('"', '\u201d', 1)
    return s


def draw():
    D = data()
    im = Image.new('RGB', (W, 3700), PAPER)
    g = ImageDraw.Draw(im)
    y, f = 60, font(212, 650, True)
    for s in TITLE:
        y += 218
        x = L
        for i, part in enumerate(curl(s).split('*')):
            g.text((x, y), part, font=f, fill=RUST if i % 2 else INK, anchor='ls')
            x += f.getlength(part)
        assert x <= R, x
    y += 26
    f = font(62, 520)
    for s in SUB:
        y += 84
        assert f.getlength(s) <= R-L, f.getlength(s)
        g.text((L, y), curl(s), font=f, fill=SEC, anchor='ls')
    y += 70
    c = Image.open(ROOT/'crops/letter_2009_goal.png').convert('RGB')
    for b in MARKS:
        part = c.crop(b)
        c.paste(ImageChops.multiply(part, Image.new('RGB', part.size, YELLOW)), b)
    q = (R-L-100)/c.width
    c = c.resize((R-L-100, round(c.height*q)), Image.Resampling.LANCZOS)
    g.rectangle((L, y, R, y+c.height+80), fill='white', outline=RULE, width=4)
    im.paste(c, (L+50, round(y+40)))
    y += c.height+80+60
    gap, w = 120, (R-L-120)/2
    top = y
    for col, (head, what) in enumerate((('Math', 'math'), ('Reading', 'reading'))):
        x0, y = L+col*(w+gap), top+112
        g.text((x0, y), head, font=font(120, 650, True), fill=INK, anchor='ls')
        y += 30
        for name, v, color in (('2009, the year of his goal', D[what, 'class of 2009'], GRAY), ('His goal for 2025', D['goal', 'by 2025'], INK), ('Class of 2024', D[what, 'class of 2024'], RUST)):
            y += 78
            g.text((x0, y), name, font=font(64, 620), fill=INK, anchor='ls')
            y += 24
            h = 206
            g.rectangle((x0, y, x0+w, y+h), fill='#efece3')
            g.rectangle((x0, y, x0+w*v/100, y+h), fill=color)
            g.text((x0+w*v/100-32, y+h/2), f'{v}%', font=font(156, 650, True), fill=INK if color == GRAY else 'white', anchor='rm')
            y += h+26
    y += 16
    f = font(45, 500)
    for s in FOOT:
        y += 61
        s = curl(s)
        assert f.getlength(s) <= R-L, (s, f.getlength(s))
        g.text((L, y), s, font=f, fill=SEC, anchor='ls')
    return im.crop((0, 0, W, round(y+74)))


if __name__ == '__main__':
    im = draw()
    out = Path(sys.argv[1])
    im.save(out)
    for w in (1000, 390):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(out.with_name(f'preview{w}__v2.png'))
    print('ok', im.size)
