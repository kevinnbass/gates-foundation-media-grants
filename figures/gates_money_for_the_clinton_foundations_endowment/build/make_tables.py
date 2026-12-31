#!/usr/bin/env python3
"""Makes three tables of this page from the Gates Foundation's list of committed grants, as downloaded. No number is typed by hand.

    python3 -IB build/make_tables.py LIST.csv OUT_FOLDER

by_year.tsv, other_clinton_names.tsv, other_grants_named.tsv. A later list can give other numbers."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

NAME = "Bill, Hillary & Chelsea Clinton Foundation"
NAMED = ["OPP52790", "INV-072375"]                       # two grants to the Clinton Health Access Initiative
raw, out = Path(sys.argv[1]).read_text(encoding="utf-8-sig"), Path(sys.argv[2])
R = list(csv.DictReader(raw[raw.index('"GRANT ID"'):].splitlines(True)))
usd = lambda r: int(r["AMOUNT COMMITTED"])
year = lambda r: int(r["DATE COMMITTED"][:4])


def put(name, head, rows):
    (out / name).write_text("\n".join("\t".join(map(str, r)) for r in [head] + rows) + "\n", encoding="utf-8")


G = [r for r in R if r["GRANTEE"] == NAME]
spans = [(str(y), [y]) for y in range(2005, 2012)] + [("2012 and 2013", [2012, 2013])] + [(str(y), [y]) for y in range(2014, 2017)] + [("2017 to 2024", range(2017, 2025)), ("2025", [2025])]
rows = [[n, sum(year(r) in s for r in G), sum(usd(r) for r in G if year(r) in s)] for n, s in spans]
if sum(r[1] for r in rows) != len(G):
    raise SystemExit("a grant lies outside the years shown")
put("by_year.tsv", ["year", "grants", "committed"], rows + [["all, 2005 to 2025", len(G), sum(map(usd, G))]])
other = defaultdict(list)
for r in R:
    n = r["GRANTEE"].lower()
    if "clinton" in n and r["GRANTEE"] != NAME and "library" not in n and "district" not in n:      # public libraries in towns called Clinton
        other[r["GRANTEE"]].append(r)
put("other_clinton_names.tsv", ["grantee", "city", "grants", "committed", "years", "largest"],
    [[n, ", ".join(sorted({r["GRANTEE CITY"] for r in g})), len(g), sum(map(usd, g)), " ".join(sorted({str(year(r)) for r in g})), max(map(usd, g))] for n, g in sorted(other.items(), key=lambda t: -sum(map(usd, t[1])))])
named = [r for r in R if r["GRANT ID"] in NAMED or r["GRANTEE"] in ("Duke University", "Smithsonian Institution") and "endowment" in r["PURPOSE"].lower() and usd(r) >= 10**7]
put("other_grants_named.tsv", ["committed", "usd", "grantee", "purpose", "grant_id"], [[r["DATE COMMITTED"], usd(r), r["GRANTEE"], " ".join(r["PURPOSE"].split()), r["GRANT ID"]] for r in sorted(named, key=lambda r: (r["GRANTEE"], r["DATE COMMITTED"]))])
