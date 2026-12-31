#!/usr/bin/env python3
"""Draw the card of this folder from tables/by_year.tsv and compare it with CARD.png.

    python3 -IB build/draw_card.py                 compares, last line card: PASS
    python3 -IB build/draw_card.py --out NEW_FILE  writes the picture"""
import csv, sys
from io import BytesIO
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw
from art import STYLE, _Text, _fonts
W, H, M, K = 3000, 3150, 130, 4
TITLE = ("AI passed climate in Gates grants.", "Now it\u2019s six to one.")
SUB = ("Dollars the Gates Foundation committed each year, 2015 to 2026,", "to grants that name climate, and to grants that name AI")
FOOT = ("Counted by the stated purpose of each grant. Most of the AI money is for health,",
        "farming and schools. The foundation\u2019s own list, updated December 15, 2026.")


def draw():
    with open(HERE.parent / "tables/by_year.tsv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    years, series = [int(r["year"]) for r in rows], {k: [int(r[k + "_usd"]) / 1e6 for r in rows] for k in ("climate", "ai")}
    font = _fonts(HERE / "fonts")
    sans, serif = lambda px, w="regular": font("sans", px, STYLE[w]), lambda px: font("serif", px, STYLE["display_weight"])
    im = Image.new("RGB", (W, H), STYLE["paper"]); pen = ImageDraw.Draw(im); said = []
    text = lambda s, f, wide=W - 2 * M: _Text(s, f, wide, s, figures=False)
    y = 120
    for s in TITLE:
        t = text(s, sans(158, "bold")); t.paint(pen, said, M, y, "ink"); y += t.height + 38
    y += 60
    for s in SUB:
        t = text(s, sans(84)); t.paint(pen, said, M, y, "body"); y += t.height + 24
    low = H - 110
    for s in reversed(FOOT):
        t = text(s, sans(70)); low -= t.height; t.paint(pen, said, M, low, "body"); low -= 24
    left, right, floor, roof = M + 60, 2010, low - 210, y + 150
    top = max(max(v) for v in series.values())
    at = lambda i, v: (left + i * (right - left) / (len(years) - 1), floor - v * (floor - roof) / top)
    for v in (100, 200, 300, 400):
        gy = round(at(0, v)[1]); pen.rectangle((M, gy - 2, right + 40, gy + 1), fill=STYLE["line"])
        t = text(f"${v} million", sans(64)); t.paint(pen, said, M, gy - 18 - t.height, "muted")
    pen.rectangle((M, floor - 2, right + 40, floor + 3), fill=STYLE["ink"])
    cross = next(i for i in range(1, len(years)) if series["ai"][i] > series["climate"][i])
    for i, yr in enumerate(years):
        t = text("\u2019" + str(yr)[2:], sans(80, "bold" if i in (cross, len(years) - 1) else "regular"))
        t.paint(pen, said, round(at(i, 0)[0] - t.width / 2), floor + 48, "ink" if i in (cross, len(years) - 1) else "body")
    for k, tone in (("climate", "ink"), ("ai", "accent")):                       # drawn four times as fine, then brought down
        big = Image.new("L", ((W) * K // 1, (floor - roof + 160) * K), 0); fine = ImageDraw.Draw(big)
        pts = [(a * K, (b - roof + 80) * K) for a, b in (at(i, v) for i, v in enumerate(series[k]))]
        fine.line(pts, fill=255, width=26 * K, joint="curve")
        for i, (a, b) in enumerate(pts):
            r = (40 if i == len(pts) - 1 else 27) * K; fine.ellipse((a - r, b - r, a + r, b + r), fill=255)
        im.paste(STYLE[tone], (0, roof - 80), big.resize((W, floor - roof + 160), Image.Resampling.LANCZOS))
    c0, c1, a0, a1 = (series[k][i] for k in ("climate", "ai") for i in (cross - 1, cross))
    f = (c0 - a0) / ((c0 - a0) + (a1 - c1)); cx, cy = at(cross - 1 + f, c0 + f * (c1 - c0)); cx, cy = round(cx), round(cy)
    im4 = Image.new("L", (200 * K, 200 * K), 0); ImageDraw.Draw(im4).ellipse((38 * K, 38 * K, 162 * K, 162 * K), outline=255, width=9 * K)
    im.paste(STYLE["emphasis"], (cx - 100, cy - 100), im4.resize((200, 200), Image.Resampling.LANCZOS))
    t = text(f"{years[cross]}: AI passes climate", sans(96, "bold")); ty = round(at(0, 262)[1])
    t.paint(pen, said, cx - t.width + 40, ty, "emphasis")
    pen.rectangle((cx - 3, ty + t.height + 26, cx + 3, cy - 74), fill=STYLE["emphasis"])
    def number(k, year, dx, dy, tone, px=150):
        i = years.index(year); a, b = at(i, series[k][i]); n = text(f"${series[k][i]:.0f}", serif(px)); n.paint(pen, said, round(a - n.width / 2 + dx), round(b + dy - (n.height if dy < 0 else 0)), tone)
    number("climate", 2021, 0, -58, "ink"); number("ai", 2021, 0, -52, "emphasis"); number("climate", 2025, 105, -44, "ink", 118)
    for k, name, tone in (("ai", "AI", "emphasis"), ("climate", "Climate", "ink")):
        b = round(at(0, series[k][-1])[1]); n = text(f"${series[k][-1]:.0f}", serif(290), 800); m = text("million", sans(96, "bold"), 800); q = text(name, sans(140, "bold"), 800)
        x = right + 90; yy = b - 60 if k == "ai" else floor - n.height - m.height - q.height - 96
        q.paint(pen, said, x, yy, tone); n.paint(pen, said, x, yy + q.height + 44, tone); m.paint(pen, said, x, yy + q.height + n.height + 88, tone)
    b = BytesIO(); im.save(b, format="PNG"); return b.getvalue(), im


if __name__ == "__main__":
    data, im = draw()
    if len(sys.argv) == 3 and sys.argv[1] == "--out":
        Path(sys.argv[2]).write_bytes(data); print("written"); sys.exit()
    same = (HERE.parent / "CARD.png").read_bytes() == data
    print("card: PASS" if same else "card: DIFFERENT (another version of pillow moves a few pixels)"); sys.exit(not same)
