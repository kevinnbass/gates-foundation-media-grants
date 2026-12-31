#!/usr/bin/env python3
"""Draws CARD__v2.png, the grants by year: words from build/card_v2.json, bars from tables/by_year.tsv.

    python3 -IB build/draw_card_v2.py OUT.png"""
import csv
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT = "#faf9f5", "#141413", "#4a4843", "#77736a", "#e1dcd0", "#c96442", "#9a3e20"
W, M, CW, TALL = 2000, 90, 1820, 1.25


def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT / "build/fonts" / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font("inter.woff2", size, min(32, max(14, size)), weight)


def wrap(text, f, width):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if f.getlength(t) <= width:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out if max(map(f.getlength, out)) <= width else None


def lines(text, f, width):
    """As few lines as fit, and those as even as they get."""
    best, lo, hi = wrap(text, f, width), width * .5, width
    if len(best) > 1 and "\n" not in text:
        for _ in range(10):
            mid = (lo + hi) / 2
            q = wrap(text, f, mid)
            if q and len(q) <= len(best):
                hi, best = mid, q
            else:
                lo = mid
    return best


def draw():
    P = json.loads((ROOT / "build/card_v2.json").read_text(encoding="utf-8"))
    with (ROOT / P["source"]["file"]).open(encoding="utf-8", newline="") as t:
        T = {r["year"]: float(r["committed"]) for r in csv.DictReader(t, delimiter="\t")}
    V = [T[r["value"]["where"]["year"]] for r in P["rows"]]
    if sum(V) != T[P["whole"]["where"]["year"]]:
        raise SystemExit("the bars do not add up to the whole")
    for bh, step, lab in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):
        im = Image.new("RGB", (W, 9000), PAPER)
        d, y = ImageDraw.Draw(im), 78

        def text(t, f, fill, lh):
            nonlocal y
            for line in lines(t, f, CW):
                d.text((M, y), line, font=f, fill=fill)
                y += round(f.size * lh)

        def rule():
            nonlocal y
            d.rectangle([M, y, W - M, y + 3], fill=LINE)
            y += 4

        text(P["top"], font("newsreader.woff2", 104, 650, 72), INK, 1.08)
        y += 16
        text(P["below"], inter(50), INK2, 1.3)
        y += 24
        rule()
        y += 28
        fv = inter(lab + 4, 700)
        room = max(fv.getlength(r["shown"]) for r in P["rows"]) + 30
        for r, v in zip(P["rows"], V):
            on = bool(r.get("point"))
            text(r["label"], inter(lab, 600 if on else 500), ACCT if on else INK, 1.25)
            w = max(4, (CW - room) * v / max(V))
            y += 4
            d.rectangle([M, y, M + w, y + bh], fill=ACC if on else INK2)
            d.text((M + w + 22, y + bh / 2), r["shown"], font=fv, fill=INK, anchor="lm")
            y += bh + step
        rule()
        y += 22
        text(P["foot"], inter(48), MUTED, 1.32)
        if y + 66 <= TALL * W:
            return im.crop((0, 0, W, y + 66))
    raise SystemExit("too tall")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    draw().save(sys.argv[1])
