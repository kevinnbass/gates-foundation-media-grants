"""Reading, money and text helpers shared by the entries of this set."""
import csv
from decimal import Decimal
from io import BytesIO, StringIO
import json
import re

import rank_art

REDRAW = """
RECOUNT.tsv repeats the numbers on the card, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
"""


def need(ok, why):
    if not ok:
        raise ValueError(why)


def cents(value):
    need(isinstance(value, str) and re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d\d", value), "dollars need two decimals")
    return int(Decimal(value) * 100)


def usd(c):
    return f"${c // 100:,}.{c % 100:02d}" if c % 100 else f"${c // 100:,}"


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def table(columns, rows):
    out = StringIO(newline="")
    w = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n", extrasaction="raise")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def read(raw, tables, texts=()):
    need(set(raw) == set(tables) | set(texts), "table list")
    out = {}
    for name, columns in tables.items():
        rows = csv.DictReader(StringIO(raw[name].decode("utf-8"), newline=""), delimiter="\t", strict=True)
        need(rows.fieldnames == columns.split(), "wrong columns in " + name)
        out[name] = list(rows)
        need(out[name] and all(None not in r and None not in r.values() for r in out[name]), "ragged " + name)
    return out


def rows_of(page):
    """The body rows of every table in a page."""
    lines, out = page.splitlines(), []
    for i, line in enumerate(lines):
        if line.startswith("|") and not re.match(r"\|[ :|-]+\|$", line) and not (i + 1 < len(lines) and re.match(r"\|[ :|-]+\|$", lines[i + 1])):
            out.append(line)
    return out


def finish(page):
    return page.rstrip("\n") + "\n" + REDRAW


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda v: " ".join(v.splitlines())
    out = [flat(s["name"])] + ([f"{s['amount']} · {flat(s['amount_label'])}"] if "amount" in s else []) + [flat(s["measure"])]
    out += [f"{r['label']} · {r['value']}" + (f" of {r['of']}" if "of" in r else "") for r in s["rows"]]
    return ("\n".join(out + [flat(s[k]) for k in ("principle", "limits", "source")]) + "\n").encode()


def card(s, fonts):
    image, boxes = rank_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    return {"CARD.png": png.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": labels(s)}


def seat(r):
    return f"{r['party']}-{r['state']}"
