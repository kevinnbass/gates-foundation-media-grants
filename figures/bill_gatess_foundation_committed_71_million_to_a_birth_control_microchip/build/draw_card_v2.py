"""Draws CARD__v2.png, one bar a year, from tables/paid_by_year.tsv:  python3 -IB build/draw_card_v2.py OUT.png"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_look as k

TITLE = 'Gates’s foundation paid $58 million to develop one birth control implant'
UNDER = 'Paid each year, 2015 to 2025. Dark: to Microchips Biotech. Orange: to Daré Bioscience, which acquired that company in 2019.'
FOOT = ('Payments before 2015 and Daré’s grants for other products aren’t in the bars. On Oct. 30, 2026, Daré said the implant isn’t '
        'cleared for any use in humans. Source: the foundation’s tax returns for 2015 to 2025.')


def bars():
    with (k.ROOT/'tables/paid_by_year.tsv').open(encoding='utf-8', newline='') as f:
        rows = [r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if r['where it stands'].startswith('tax return')]
    return [(r['year'], int(r['paid, dollars']), r['company'] == 'Dare Bioscience') for r in rows]


def draw():
    rows = bars()
    if [r[0] for r in rows] != [str(y) for y in range(2015, 2026)] or round(sum(r[1] for r in rows)/1e6) != 58:
        raise ValueError('the eleven payments')
    c = k.Card()
    c.text(TITLE, k.serif(104), k.INK, 1.08)
    c.y += 16
    c.text(UNDER, k.inter(50), k.SEC, 1.3)
    c.y += 24
    c.rule()
    c.y += 28
    f, thick = k.inter(54, 700), 56
    room, top = max(f.getlength(f'${n:,}') for _, n, _ in rows)+30, max(n for _, n, _ in rows)
    for year, n, dare in rows:
        c.text(year, k.inter(50, 600 if dare else 500), k.RUST if dare else k.INK, 1.25)
        c.y += 4
        w = (k.CW-room)*n/top
        c.d.rectangle([k.M, c.y, k.M+w, c.y+thick], fill=k.ORANGE if dare else k.SEC)
        c.d.text((k.M+w+22, c.y+thick/2), f'${n:,}', font=f, fill=k.INK, anchor='lm')
        c.y += thick+24
    c.rule()
    c.y += 22
    c.text(FOOT, k.inter(48), k.MUTED, 1.32)
    return c.done()


def pictures():
    return k.pictures(draw(), 2)


if __name__ == '__main__':
    k.save(draw())
