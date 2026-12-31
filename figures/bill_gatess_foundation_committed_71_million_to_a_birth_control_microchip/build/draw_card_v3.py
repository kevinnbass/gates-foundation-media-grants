"""Draws CARD__v3.png, a passage of Smithsonian magazine with two marks:  python3 -IB build/draw_card_v3.py OUT.png
card_v3/passage.png is the cut from the saved page, card_v3/marks.json has the places of the yellow in it."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_look as k

HERE = Path(__file__).resolve().parent/'card_v3'
TOP = 'Smithsonian magazine, July 10, 2014'
BELOW = 'A woman would turn off her birth control chip with a remote'
FOOT = 'In 2014 it was in development, not on sale. The yellow is ours.'


def passage():
    with Image.open(HERE/'passage.png') as f:
        im = f.convert('RGB')
    yellow = Image.new('RGB', im.size, 'white')
    d = ImageDraw.Draw(yellow)
    for box in json.loads((HERE/'marks.json').read_text()):
        d.rectangle(box, fill=(255, 226, 122))
    return ImageChops.multiply(im, yellow)


def draw():
    c = k.Card()
    c.text(TOP, k.inter(60, 600), k.SEC, 1.2)
    c.y += 14
    c.rule()
    c.y += 40
    im, pad = passage(), 30
    w = k.CW-2*pad
    im = im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
    h = im.height+2*pad
    c.d.rectangle([k.M, c.y, k.W-k.M, c.y+h], fill=im.getpixel((2, 2)), outline=k.LINE, width=4)
    c.im.paste(im, (k.M+pad, c.y+pad))
    c.y += h+48
    c.text(BELOW, k.serif(84), k.INK, 1.1)
    c.y += 14
    c.text(FOOT, k.inter(48), k.MUTED, 1.35)
    return c.done()


def pictures():
    return k.pictures(draw(), 3)


if __name__ == '__main__':
    k.save(draw())
