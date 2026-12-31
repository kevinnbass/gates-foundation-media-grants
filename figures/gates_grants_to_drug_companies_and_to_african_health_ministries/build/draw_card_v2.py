"""Draw CARD__v2.png again from the tables of this folder and compare it with the one here.

    python3 -IB build/draw_card_v2.py OUT.png"""
import csv
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PAPER, INK, INK2, MUTED, LINE, RUST, RUST_TEXT = "#faf9f5", "#141413", "#4a4843", "#77736a", "#e1dcd0", "#c96442", "#9a3e20"
W, M, CW = 2000, 90, 1820        # width, margin, width of the text
SHOWN = 12                       # companies with a bar of their own
MINISTRIES = "All 19 health ministries of Africa on the list, together"
TITLE = "More Gates money for Pfizer than all of Africa\u2019s health ministries"
BELOW = "Money the Gates Foundation has committed, on its list of December 1, 2026: the top 12 of the 29 drug companies we counted, and all 19 African health ministries on it"
FOOT = ("The other 17: $255 million together. Not counted: Inventprise and state-owned Bio Farma, each with more than Novavax, and other firms. "
        "Africa\u2019s health agencies, institutes and two governments aren\u2019t ministries: with them it\u2019s $548 million. Committed isn\u2019t paid. Source: Gates Foundation, committed grants.")


def table(name):
    with (ROOT / f"tables/{name}.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def dollars(rows):
    return sum(int(r["usd_committed"]) for r in rows)


def data():
    """the bars, largest first: (label, dollars, is it a company), and a check of every number in the words of the card"""
    C, H, B, N = map(table, ("companies", "health_ministries", "other_public_health_bodies", "two_makers_not_counted"))
    C.sort(key=lambda r: -int(r["usd_committed"]))
    novavax = dollars(r for r in C if r["company"] == "Novavax")
    assert (len(C), len(H), len(C) - SHOWN) == (29, 19, 17)
    assert round(dollars(C[SHOWN:]) / 1e6) == 255 and round(dollars(H + B) / 1e6) == 548
    assert all(dollars(r for r in N if r["grantee"] == g) > novavax for g in ("Inventprise, Inc.", "PT. Bio Farma (Persero)"))
    bars = [(r["company"].replace("'", "\u2019"), int(r["usd_committed"]), True) for r in C[:SHOWN]] + [(MINISTRIES, dollars(H), False)]
    return sorted(bars, key=lambda b: -b[1])


def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT / "build/fonts" / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font("inter.woff2", size, min(32, max(14, size)), weight)


def wrap(text, f, width):
    out, line = [], ""
    for word in text.split():
        longer = (line + " " + word).strip()
        if f.getlength(longer) <= width:
            line = longer
        else:
            out.append(line)
            line = word
    out.append(line)
    return out if max(map(f.getlength, out)) <= width else None


def lines(text, f):
    """as few lines as fit, and those as even as they get"""
    best, low, high = wrap(text, f, CW), CW * .5, CW
    if len(best) > 1:
        for _ in range(10):
            middle = (low + high) / 2
            made = wrap(text, f, middle)
            if made and len(made) <= len(best):
                high, best = middle, made
            else:
                low = middle
    return best


def draw():
    im = Image.new("RGB", (W, 4000), PAPER)
    d = ImageDraw.Draw(im)
    y = 78

    def text(words, f, fill, height):
        nonlocal y
        for line in lines(words, f):
            d.text((M, y), line, font=f, fill=fill)
            y += round(f.size * height)

    def rule():
        nonlocal y
        d.rectangle([M, y, W - M, y + 3], fill=LINE)
        y += 4

    text(TITLE, font("newsreader.woff2", 104, 650, 72), INK, 1.08)
    y += 16
    text(BELOW, inter(50), INK2, 1.3)
    y += 24
    rule()
    y += 28
    bars, bold = data(), inter(52, 700)
    shown = [f"${v / 1e6:.1f} million" for _, v, _ in bars]
    room = max(map(bold.getlength, shown)) + 30
    for (label, value, company), number in zip(bars, shown):
        text(label, inter(48, 600 if company else 500), RUST_TEXT if company else INK, 1.25)
        y += 4
        w = (CW - room) * value / bars[0][1]
        d.rectangle([M, y, M + w, y + 44], fill=RUST if company else INK2)
        d.text((M + w + 22, y + 22), number, font=bold, fill=INK, anchor="lm")
        y += 60
    rule()
    y += 22
    text(FOOT, inter(48), MUTED, 1.32)
    return im.crop((0, 0, W, y + 66))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    made = draw()
    made.save(sys.argv[1])
    with Image.open(ROOT / "CARD__v2.png") as here:
        if here.size != made.size or ImageChops.difference(here.convert("RGB"), made).getbbox():
            raise SystemExit("card v2: DIFFERENT")
    print("card v2: PASS")
