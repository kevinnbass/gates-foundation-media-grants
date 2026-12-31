"""draw_card.py CARD.png: draws the card from crops/letter_2009_goal.png and tables/goal_and_test.tsv. The three bars run on one scale from 0 to 100 percent. The same files always give the same picture."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
from bigcard import font, W, L, R, PAPER, INK, SEC, RULE, RUST, YELLOW
TITLE = ["Bill Gates's goal: 80 percent ready for", 'college. *In math: 33 percent.*']
SUB = 'He wrote the goal in 2009, for all of America. The federal test measured the class of 2024.'
FOOT = ['A test shows where students stand, not why. He called the goal probably harder than anything else his foundation works on.',
        'Sources: Bill Gates, Annual Letter 2009, gatesfoundation.org (above, the yellow is ours); National Assessment Governing Board,',
        'September 9, 2025, 12th graders tested from January to March 2024.']
MARKS = [(2158, 18, 2674, 140), (682, 332, 1047, 454)]           # left, top, right, bottom of the marked words in the crop
NAMES = ['His goal, by 2025', 'Class of 2024, ready for college math', 'Class of 2024, ready for college reading']


def data():
    with (ROOT/'tables/goal_and_test.tsv').open(encoding='utf-8', newline='') as f:
        return [int(r['percent']) for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)][:3]


def draw():
    im = Image.new('RGB', (W, 3700), PAPER)
    g = ImageDraw.Draw(im)
    y, f = 50, font(158, 650, True)
    for s in TITLE:
        y += 166
        x = L
        for i, part in enumerate(s.replace("'", '\u2019').split('*')):
            g.text((x, y), part, font=f, fill=RUST if i % 2 else INK, anchor='ls')
            x += f.getlength(part)
        assert x <= R, x
    y += 104
    f = font(62, 520)
    assert f.getlength(SUB) <= R-L
    g.text((L, y), SUB, font=f, fill=SEC, anchor='ls')
    y += 76
    c = Image.open(ROOT/'crops/letter_2009_goal.png').convert('RGB')
    for b in MARKS:
        part = c.crop(b)
        c.paste(ImageChops.multiply(part, Image.new('RGB', part.size, YELLOW)), b)
    q = (R-L-100)/c.width
    c = c.resize((R-L-100, round(c.height*q)), Image.Resampling.LANCZOS)
    g.rectangle((L, y, R, y+c.height+80), fill='white', outline=RULE, width=4)
    im.paste(c, (L+50, round(y+40)))
    y += c.height+80+50
    k = (R-L)/100
    for i, (n, v) in enumerate(zip(NAMES, data())):
        y += 90
        g.text((L, y), n, font=font(76, 650), fill=INK, anchor='ls')
        y += 30
        h = 230
        g.rectangle((L, y, R, y+h), fill='#efece3')
        g.rectangle((L, y, L+v*k, y+h), fill=INK if i == 0 else RUST)
        g.text((L+v*k-40, y+h/2), f'{v}%', font=font(170, 650, True), fill='white', anchor='rm')
        y += h+34
    y += 20
    f = font(46, 500)
    for s in FOOT:
        y += 62
        assert f.getlength(s) <= R-L, (s, f.getlength(s))
        g.text((L, y), s, font=f, fill=SEC, anchor='ls')
    return im.crop((0, 0, W, round(y+74)))


if __name__ == '__main__':
    im = draw()
    out = Path(sys.argv[1])
    im.save(out)
    for w in (1000, 390):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(out.with_name(f'preview{w}.png'))
    print('ok', im.size)
