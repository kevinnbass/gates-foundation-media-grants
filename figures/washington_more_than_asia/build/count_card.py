"""What the card says, counted from tables/washington_grants.tsv and tables/asia_grants.tsv, and held against the tables that count.py makes.
The place is the grantee's address, as the foundation prints it."""
import csv
from decimal import Decimal
from io import StringIO

from words import billion, million, need, rows, rule, text

TABLES = ("washington_grants", "asia_grants", "washington_names", "asia_countries", "cuts", "region_served", "summary")
NAMES = [("The One Campaign", "The One Campaign", ""), ("RESULTS Educational Fund, Inc.", "RESULTS Educational Fund", ""), ("The Aspen Institute Inc", "The Aspen Institute", ""),
         ("Center for Global Development", "Center for Global Development", ""), ("New America", "New America", ""), ("Brookings Institution", "Brookings Institution", ""),
         ("National Governors Association Center for Best Practices", "National Governors Association Center for Best Practices", ""), ("USAID", "USAID", "a U.S. government agency"),
         ("National Public Radio, Inc.", "National Public Radio", ""), ("Center for American Progress", "Center for American Progress", ""), ("American Enterprise Institute", "American Enterprise Institute", "")]
BANKS = ("International Bank for Reconstruction and Development", "International Development Association", "International Finance Corporation", "International Monetary Fund", "Inter-American Development Bank", "Pan American Health Organization")
FUNDS = ("United Negro College Fund, Inc.", "The GAVI Campaign")


def grants(data):
    """The two lists of grants are ordinary tab-separated tables with quoted cells."""
    csv.field_size_limit(10**9)
    return list(csv.DictReader(StringIO(data.decode("utf-8"), newline=""), delimiter="\t"))


def sums(tables):
    usd = lambda r: Decimal(r["amount_usd"] or 0)
    west, east = grants(tables["washington_grants"]), grants(tables["asia_grants"])
    need({r["state"] for r in west} == {"District of Columbia"} and len({r["grant_id"] for r in west + east}) == len(west) + len(east), "a grant twice or outside Washington")
    w, a = sum(map(usd, west)), sum(map(usd, east))
    by = {}
    for r in west:
        by[r["grantee"]] = by.get(r["grantee"], 0) + usd(r)
    cut = w - sum(by[n] for n in BANKS + FUNDS)
    need({r["grantee"]: int(r["committed_usd"]) for r in rows(tables["washington_names"])} == {k: round(v) for k, v in by.items()}, "the count differs from tables/washington_names.tsv")
    land = {}
    for r in east:
        land[r["country"]] = land.get(r["country"], 0) + usd(r)
    need({r["country"]: int(r["committed_usd"]) for r in rows(tables["asia_countries"])} == {k: round(v) for k, v in land.items()}, "the count differs from tables/asia_countries.tsv")
    cuts = rows(tables["cuts"])
    need([int(cuts[0]["washington_usd"]), int(cuts[0]["asia_usd"]), int(cuts[2]["washington_usd"])] == [round(w), round(a), round(cut)], "the count differs from tables/cuts.tsv")
    listed = {r["what"]: r["value"] for r in rows(tables["summary"])}
    need((listed["Washington, usd"], listed["Asia, usd"], listed["names in Washington, D.C., as printed"], listed["countries and territories in Asia"]) == (str(round(w)), str(round(a)), str(len(by)), str(len(land))), "the count differs from tables/summary.tsv")
    [served] = [int(r["committed_usd"]) for r in rows(tables["region_served"]) if r["region_served"] == "ASIA"]
    return w, a, cut, served, by, len(land)


def card(tables, pictures=None):
    w, a, cut, served, by, lands = sums(tables)
    need(cut > a and served > a, "a sentence of the card does not hold")
    side = lambda label, value, color, tone, note: dict(label=label, value=billion(value), color=color, note=note, parts=[dict(usd=int(value), tone=tone)])
    return [text("Gates Foundation money, 1994 to 2026, committed to groups in", 66, (104, 88), color="body"),
            dict(kind="pair", bars=True, after=56, sides=[side("Washington, D.C.", w, "emphasis", "accent", f"{len(by)} names in one city"), side("All of Asia", a, "ink", "ink", f"{lands} countries and territories")]),
            text(f"By the region served it differs: grants for Asia alone, {billion(served)}.", 56, (84, 76), "bold"),
            rule(50), text("Some of the names in Washington", 30, (84, 84), "bold"),
            dict(kind="rows", after=44, rows=[dict(label=shown, value=million(by[name]), mark=name == "USAID", note=note) for name, shown, note in NAMES]),
            rule(46), text("This is where the grantee sits, not where the money works.", 34, (84, 76), "bold"),
            text(f"Without the World Bank and other international banks, the scholarships and the vaccine fund: {billion(cut)}.", 32, (80, 74), color="body", lines=2),
            text("The foundation’s list of committed grants, updated Dec. 1, 2026.", 0, (80, 74), color="body")]


ALT = "Two numbers side by side, each over a bar on one scale, then eleven names in Washington with their sums. USAID is marked."


def rules(tables, pictures=None):
    w, a, cut, served, by, lands = sums(tables)
    left = "".join(f"  - {n}, ${round(by[n]):,}\n" for n in BANKS + FUNDS)
    return f"""# The rules behind the card

- Every sum is money committed, as the foundation's list prints it, from 1994 to 2026. The first grant to an address in Washington or in Asia is of 1996.
- "Washington, D.C." is every grant whose grantee has the state "District of Columbia": ${round(w):,} under {len(by)} names as printed.
- "All of Asia" is every grant whose grantee has its address in one of {lands} countries and territories, listed in `build/count.py`: ${round(a):,}.
- "Grants for Asia alone" is every grant of the whole list whose region served is Asia and no other, wherever the grantee sits: ${served:,} (`tables/region_served.tsv`).
- The names are eleven of the {len(by)}, chosen because readers know them, each with the sum under exactly that name. Other spellings and related groups are not added: "The One Campaign / RED" stands apart. The list prints "Inc" behind three of them, the card leaves it out.
- "Without the World Bank and other international banks, the scholarships and the vaccine fund" takes these names off, ${round(cut):,} is left:
{left}
- Each sum is rounded by itself, from the exact sum.

`build/count.py --check` recounts the tables. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
"""
