"""Draw a few named bars from zero, one of them marked, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string comes from the caller, nothing is counted here.

From the top: kicker and hairline; the headline; where given, one accent stripe with a large number and its label;
the measure; the bars, all on one scale from zero, each with its value at its end; the foot. The marked row alone is in
the accent, its value large. Spare height goes into the bars.
"""
from decimal import Decimal
from pathlib import Path
import re

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, SPINE, STRIPE, INDENT = 4, 6, 22, 104
TO_BAR, TO_VALUE = 44, 36
TEXT = ("kicker", "name", "measure", "principle", "limits", "source")
_VALUE = re.compile(r"(\$?)((?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)(?:\.[0-9]{2})?)")


def _number(text):
    m = _VALUE.fullmatch(text)
    if not m:
        raise ValueError("a bar needs a plain count or a plain dollar figure")
    return m[1], Decimal(m[2].replace(",", ""))


def check(spec):
    if not isinstance(spec, dict) or not set(TEXT) | {"rows", "mark"} <= set(spec) <= set(TEXT) | {"rows", "mark", "amount", "amount_label"}:
        raise ValueError("expected the exact keys of a bar card")
    if ("amount" in spec) != ("amount_label" in spec):
        raise ValueError("a large number needs its label")
    for key in TEXT + (("amount", "amount_label") if "amount" in spec else ()):
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    if not isinstance(spec["rows"], list) or not 3 <= len(spec["rows"]) <= 7:
        raise ValueError("expected three to seven bars")
    for r in spec["rows"]:
        if not isinstance(r, dict) or not {"label", "value"} <= set(r) <= {"label", "value", "of"} or not all(isinstance(v, str) and v.strip() for v in r.values()):
            raise ValueError("each bar holds a name, a value and at most what it is of")
    drawn = [_number(r["value"]) for r in spec["rows"]]
    if len({unit for unit, _ in drawn}) != 1 or [r["label"] for r in spec["rows"]].count(spec["mark"]) != 1:
        raise ValueError("the bars share one unit, and one of them is marked")
    values = [v for _, v in drawn]
    if values != sorted(values, reverse=True) or values[0] <= 0:
        raise ValueError("the bars must fall in order")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
        """The largest size that keeps the text on one line, and only then more lines."""
        for most in dict.fromkeys((lines,) if "\n" in text else (1, lines)):
            for px in sizes:
                try:
                    return _Text(text, face(px), width, key, most, tracking=tracking)
                except _DoesNotFit as exc:
                    reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["kicker"].upper(), "kicker", lambda px: sans(px, "medium"), range(74, 69, -1), 1, tracking=6), MARGIN, MARGIN, "muted") + 50
    rect(MARGIN, y, SPAN, HAIR, "line")
    y = write(largest(spec["name"], "name", serif, range(232, 159, -2), 3), MARGIN, y + HAIR + 66)
    if "amount" in spec:
        top = y + 70
        y = write(_Text(spec["amount"], serif(430), SPAN - INDENT, "amount", figures=True), MARGIN + INDENT, top, "emphasis") + 46
        y = write(largest(spec["amount_label"], "amount label", lambda px: sans(px, "medium"), range(108, 87, -1), 2, SPAN - INDENT), MARGIN + INDENT, y)
        rect(MARGIN, top, STRIPE, y - top, "accent")
    y = write(largest(spec["measure"], "measure", sans, range(98, 83, -1), 2), MARGIN, y + 62, "body") + 54

    foot = [(_Text(spec[k], sans(84, w), SPAN, k, 2), c, gap) for k, w, c, gap in (
        ("principle", "bold", "ink", 42), ("limits", "regular", "body", 38), ("source", "regular", "muted", 0))]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    pitch = (low - 60 - y) // len(spec["rows"])
    bar = min(pitch * 76 // 100, 230)
    if bar < 100:
        raise ValueError("shorten the text (the bars get too thin)")
    size = min(112, bar * 4 // 5)
    names = [_Text(r["label"], sans(size, "bold" if r["label"] == spec["mark"] else "medium"), SPAN // 2, "bar name") for r in spec["rows"]]
    x0 = MARGIN + max(b.width for b in names) + TO_BAR
    values = []
    for r in spec["rows"]:
        marked = r["label"] == spec["mark"]
        value = _Text(r["value"], serif(bar * (126 if marked else 92) // 100), SPAN, "value", figures=True)
        values.append((value, _Text("of " + r["of"], sans(max(84, bar // 2)), SPAN, "whole") if "of" in r else None))
    numbers = [_number(r["value"])[1] for r in spec["rows"]]
    room = [MARGIN + SPAN - x0 - TO_VALUE - v.width - (w.width + 30 if w else 0) for v, w in values]
    scale = min(Decimal(r) / n for r, n in zip(room, numbers) if n)
    line = _Text("Hx", sans(size, "medium"), SPAN, "line")
    for r, words, (value, whole), n in zip(spec["rows"], names, values, numbers):
        marked, top = r["label"] == spec["mark"], y + (pitch - bar) // 2
        ops.append(("text", words, MARGIN, top + (bar - line.height) // 2 + line.first_baseline - words.first_baseline, "emphasis" if marked else "ink"))
        width = max(round(n * scale), 8) if n else 0                # a value under one phone pixel still shows as a sliver
        rect(x0, top, width, bar, "accent" if marked else "muted")
        rect(x0 - SPINE, y, SPINE, pitch, "body")
        at = x0 + width + TO_VALUE
        high = top + (bar - value.height) // 2
        write(value, at, high, "emphasis" if marked else "ink")
        if whole:
            write(whole, at + value.width + 30, high + value.first_baseline - whole.first_baseline, "body")
        y += pitch
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=STYLE[op[2]])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
