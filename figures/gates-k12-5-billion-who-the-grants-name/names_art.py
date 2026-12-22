"""Draw one question, two answers side by side as large counts, then the largest names behind one of them, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px wide and every visible line with its [left, top, right, bottom] box.
Layout only: every string comes from the caller, nothing is counted here.

From the top: the question; two halves with a line between them, each with a giver, a count, what is counted and a note, the first in ink,
the second in the red of this set; a hairline; the title of the list and one line a name with its sum; the foot.
"""
from pathlib import Path
import re

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

WIDTH, HEIGHT, MARGIN = 3000, 3300, 130
SPAN = WIDTH - 2 * MARGIN
HAIR, LINE, GAP = 4, 6, 140
TEXT = ("name", "list_title", "principle", "limits", "source")
_SUM = re.compile(r"\$[0-9]{1,3}\.[0-9] million")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "names"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a names card")
    if len(spec["pair"]) != 2 or any(set(p) != {"giver", "count", "unit", "note"} or not all(v.strip() for v in p.values()) for p in spec["pair"]):
        raise ValueError("two givers, each with a count, its unit and a note")
    names = spec["names"]
    if not 5 <= len(names) <= 12 or any(set(n) != {"name", "value"} or not _SUM.fullmatch(n["value"]) for n in names):
        raise ValueError("five to twelve names, each with its sum")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
        for px in sizes:
            try:
                return _Text(text, face(px), width, key, lines, tracking=tracking)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["name"], "name", serif, range(240, 169, -2), 1), MARGIN, MARGIN) + 100
    half, top = (SPAN - GAP) // 2, y
    size = next(px for px in range(112, 83, -1) if all(_Text(p["giver"].upper(), sans(px, "bold"), 9999, "giver", tracking=4).width <= half for p in spec["pair"]))
    big = next(px for px in range(360, 199, -2) if all(_Text(p["count"], serif(px), 9999, "count").width <= half for p in spec["pair"]))
    givers = [_Text(p["giver"].upper(), sans(size, "bold"), half, "giver", tracking=4) for p in spec["pair"]]
    counts = [_Text(p["count"], serif(big), half, "count", figures=True) for p in spec["pair"]]
    units = [_Text(p["unit"], sans(150, "bold"), half, "unit") for p in spec["pair"]]
    base = top + max(g.height for g in givers) + 56 + max(c.first_baseline for c in counts)          # both counts stand on one line
    notes = [_Text(p["note"], sans(88), half, "note", 3) for p in spec["pair"]]
    ends = []
    for i, p in enumerate(spec["pair"]):
        x, color = MARGIN + i * (half + GAP), ("ink", "emphasis")[i]
        write(givers[i], x, top, color)
        write(counts[i], x, base - counts[i].first_baseline, color)
        write(units[i], x, base + 60 + max(u.first_baseline for u in units) - units[i].first_baseline, color)
        ends.append(write(notes[i], x, base + 60 + max(u.height for u in units) + 48 + max(q.first_baseline for q in notes) - notes[i].first_baseline, "body"))
    y = max(ends)
    rect(WIDTH // 2 - LINE // 2, top, LINE, y - top, STYLE["muted"])
    y += 66
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y = write(largest(spec["list_title"], "list title", lambda px: sans(px, "bold"), range(100, 87, -1), 1), MARGIN, y + HAIR + 56) + 40

    foot = [(_Text(spec["principle"], sans(88, "bold"), SPAN, "principle", 1), "ink", 34), (_Text(spec["limits"], sans(80), SPAN, "limits", 2), "muted", 34), (_Text(spec["source"], sans(80), SPAN, "source", 2), "muted", 0)]
    low = HEIGHT - MARGIN - sum(b.height + gap for b, _, gap in foot)
    row = (low - 50 - y) // len(spec["names"])
    if row < 92:
        raise ValueError("shorten the text (the names stand too close)")
    line = _Text("Dg", sans(84), SPAN, "row")
    for n in spec["names"]:
        at = y + (row - line.height) // 2 + line.first_baseline
        name, value = _Text(n["name"], sans(84), SPAN, "row"), _Text(n["value"], sans(84, "medium"), SPAN, "row", figures=True)
        if name.width + value.width + 60 > SPAN:
            raise ValueError("shorten the text (a name runs into its sum)")
        write(name, MARGIN, at - name.first_baseline)
        write(value, MARGIN + SPAN - value.width, at - value.first_baseline)
        y += row
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (WIDTH, HEIGHT), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
