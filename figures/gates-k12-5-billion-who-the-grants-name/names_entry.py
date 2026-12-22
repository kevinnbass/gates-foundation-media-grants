"""The names on one foundation's school money beside the children of one gift, counted from the grants beside this file."""
from collections import defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO, StringIO
import re

import names_art
from common import finish, need, rows_of, table, text

ALSO = ("names_art.py",)
TABLES = {"tables/GRANTS.tsv": "grant_id grantee division date year months amount_usd website city state country region_served topic",
          "tables/GRANTEES.tsv": "place grantee grants committed_usd first last city state country joined_name", "tables/TOTALS.tsv": "measure value",
          "sources.tsv": "source_id what address sha256 what_it_says"}
TEXTS = ("README.md", "LIMITS.md", "build/count.py")


def load(raw):
    need(set(raw) == set(TABLES) | set(TEXTS), "table list")
    out = {}
    for name, columns in TABLES.items():
        quoting = csv.QUOTE_MINIMAL if name == "sources.tsv" else csv.QUOTE_NONE
        rows = csv.DictReader(StringIO(raw[name].decode("utf-8"), newline=""), delimiter="\t", quoting=quoting, strict=True)
        need(rows.fieldnames == columns.split(), "wrong columns in " + name)
        out[name] = list(rows)
        need(out[name] and all(None not in r and None not in r.values() for r in out[name]), "ragged " + name)
    return out


def recount(t, case):
    sums, seen, grants = defaultdict(int), defaultdict(int), t["tables/GRANTS.tsv"]
    for g in grants:
        need(case["topic"] in g["topic"].split("|"), "a grant of another topic")
        need(re.fullmatch(r"\d+", g["amount_usd"]), "a sum that is not whole dollars")
        sums[g["grantee"]] += int(g["amount_usd"])
        seen[g["grantee"]] += 1
    listed = t["tables/GRANTEES.tsv"]
    need({r["grantee"]: (int(r["committed_usd"]), int(r["grants"])) for r in listed} == {k: (v, seen[k]) for k, v in sums.items()} and len(listed) == len(sums), "the names differ from the grants")
    money = [int(r["committed_usd"]) for r in listed]
    need(money == sorted(money, reverse=True) and [int(r["place"]) for r in listed] == list(range(1, len(listed) + 1)), "order of the names")
    totals = {r["measure"]: r["value"] for r in t["tables/TOTALS.tsv"]}
    dates = [g["date"] for g in grants]
    need((int(totals["grants"]), int(totals["committed_usd"]), int(totals["names_as_printed"]), totals["first_month"], totals["last_month"]) == (len(grants), sum(money), len(listed), min(dates), max(dates)), "the totals differ")
    joined = int(totals["names_after_joining_spellings"])
    need(joined == len({r["joined_name"] for r in listed}) and round(joined, -2) == round(len(listed), -2), "the count of names after joining spellings")
    districts = [r["grantee"] for r in listed if re.search(r"\b(Public Schools|School District|County Schools)\b", r["grantee"])]
    need(set(case["districts"]) <= set(districts), "the school districts on the list")
    return dict(grants=len(grants), usd=sum(money), names=len(listed), about=round(joined, -2), first=min(dates)[:4], last=max(dates)[:4], listed=listed, districts=len(districts))


def spec(t, case):
    n = recount(t, case)
    [gift] = [s for s in t["sources.tsv"] if s["address"] == case["gift_page"]]
    need(f"\"Two shares of SpaceX stock have been deposited into more than {case['children']} accounts\"" in gift["what_it_says"].replace("“", '"') or
         f"Two shares of SpaceX stock have been deposited into more than {case['children']} accounts" in gift["what_it_says"], "the gift's page says something else")
    million = lambda v: f"${(Decimal(v) / 10**6).quantize(Decimal('.1'), ROUND_HALF_UP)} million"
    billion = f"${(Decimal(n['usd']) / 10**9).quantize(Decimal('.1'), ROUND_HALF_UP)} billion"
    short = lambda name: re.sub(r",? (?:Inc\.|LLC)$", "", name)
    words = dict(billion=billion, about=f"{n['about']:,}", first=n["first"], last=n["last"], topic=case["topic"], children=case["children"], names=f"{n['names']:,}")
    return dict(name=case["name"], pair=[dict(giver=case["givers"][0], count=case["children"], unit="children", note=case["notes"][0].format(**words)),
                                         dict(giver=case["givers"][1], count="0", unit="children", note=case["notes"][1].format(**words))],
                names=[dict(name=short(r["grantee"]), value=million(int(r["committed_usd"]))) for r in n["listed"][:case["rows"]]],
                **{k: case[k].format(**words) for k in ("list_title", "principle", "limits", "source")})


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda v: " ".join(v.splitlines())
    return ("\n".join([s["name"]] + [f"{p['giver'].upper()} · {p['count']} {p['unit']} · {flat(p['note'])}" for p in s["pair"]] + [s["list_title"]] +
                      [f"{n['name']} · {n['value']}" for n in s["names"]] + [flat(s[k]) for k in ("principle", "limits", "source")]) + "\n").encode()


def readme(raw, t, case):
    n, page = recount(t, case), raw["README.md"].decode("utf-8")
    shown = rows_of(page)
    need(len(shown) == 10 and all((r.split(" | ")[1], r.split(" | ")[-1].strip(" |")) == (g["grantee"], f"${int(g['committed_usd']):,}") for r, g in zip(shown, n["listed"])), "the README table differs from the grants")
    for words in (f"has {n['grants']:,} grants", f"They come to ${n['usd']:,}", f"committed to {n['names']:,} names", "All of them are organizations. None is a person."):
        need(words in page, "the README does not say: " + words)
    need("The two gifts are not the same size" in raw["LIMITS.md"].decode("utf-8") and "Public school districts are on the list" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name the sizes and the districts")
    return finish(page).encode()


def files(raw, case, fonts):
    t = load(raw)
    s = spec(t, case)
    image, boxes = names_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": labels(s), "README.md": readme(raw, t, case), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["place", "name", "committed_usd"], [dict(place=r["place"], name=r["grantee"], committed_usd=r["committed_usd"]) for r in recount(t, case)["listed"][:case["rows"]]])}
