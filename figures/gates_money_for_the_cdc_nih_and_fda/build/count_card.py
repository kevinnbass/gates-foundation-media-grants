"""What the card says, added up from tables/grants.tsv and tables/tb_alliance_grants.tsv, the grants of the foundation's own list, and held against tables/sums.tsv.
"Its foundation" is the private foundation that Congress set up beside an agency. "The agency itself" is the agency or a named part of it."""
import json
from words import fixed, million, need, rows, rule, text

TABLES = ("grants", "tb_alliance_grants", "sums", "the_three_laws")
NAMES = {"NIH": "National Institutes of Health", "CDC": "Centers for Disease Control and Prevention", "FDA": "Food and Drug Administration"}
TO = ("its foundation", "the agency")


def sums(tables):
    grants, alliance, given, laws = (rows(tables[n]) for n in TABLES)
    need(len({g["grant_id"] for g in grants + alliance}) == len(grants) + len(alliance), "a grant twice")
    part = {(a, k): sum(int(g["usd"]) for g in grants if (g["agency"], g["to"]) == (a, k)) for a in NAMES for k in TO}
    whole, other = sum(int(g["usd"]) for g in grants), sum(int(g["usd"]) for g in alliance)
    need(sum(part.values()) == whole, "a grant outside the three rows")
    listed = {(r["agency"], r["to"]): int(r["usd"]) for r in given}
    need(all(listed[k] == v for k, v in part.items()) and (listed["everything", ""], listed["TB Alliance", ""]) == (whole, other), "the count differs from tables/sums.tsv")
    years = sorted(g["committed"][:4] for g in grants)
    need({r["agency"] for r in laws} == set(NAMES) and all("shall not be an agency" in r["what_it_is_not"] for r in laws), "not three laws")
    return grants, part, whole, other, (years[0], years[-1])


def fellow(grants, pictures):
    """The grant on the card is in the list, and its purpose is the page's."""
    cut = json.loads(pictures["CUT.json"])
    [g] = [g for g in grants if "FDA review division" in g["purpose"]]
    need(cut["words"] == g["purpose"] and cut["marked_words"] in g["purpose"] and g["grant_id"].lower() in cut["address"], "not the words of the list")
    need((g["committed"], g["agency"], g["to"]) == ("2014-10", "FDA", "its foundation"), "another grant")
    return cut, g


def card(tables, pictures):
    grants, part, whole, other, years = sums(tables)
    cut, g = fellow(grants, pictures)
    one = lambda v: f"${fixed(v / 10**6, '.1')} million"
    return [text("The Gates Foundation’s money for the CDC, the NIH, the FDA and their foundations", 78, (126, 110), "bold", lines=2),
            text(million(whole), 40, (400, 340), color="emphasis", face="serif"),
            text(f"committed, {years[0]} to {years[1]}", 92, (100, 90), color="body"),
            dict(kind="agencies", keys=["to its foundation", "to the agency itself"], bar=106, gap=70, after=96,
                 rows=[dict(label=a, name=n, usd=[part[a, k] for k in TO], values=[one(part[a, k]) for k in TO]) for a, n in NAMES.items()]),
            dict(kind="picture", file="CUT.png", marks=cut["marks"], words=cut["marked_words"], where=f"One of the grants, October 2014, ${int(g['usd']):,}, on the Gates Foundation’s own page", after=70),
            text(f"It also committed {million(other)} to the TB Alliance,\nwhich develops tuberculosis drugs.", 60, (92, 84), "bold", lines=2),
            text("Congress set up the three foundations by law.\nThe Gates Foundation’s own list, updated Dec. 1, 2026.", 0, (74, 70), color="body", lines=2)]


ALT = "A large sum, then three agencies one below the other, each with two bars on one scale. Below is a cut from the foundation's own page of one grant."


def rules(tables, pictures):
    grants, part, whole, other, years = sums(tables)
    cut, g = fellow(grants, pictures)
    lines = "".join(f"- {a}: ${part[a, TO[0]]:,} to its foundation, ${part[a, TO[1]]:,} to the agency itself.\n" for a in NAMES)
    return f"""# The rules behind the card

- The large number is all {len(grants)} grants of `tables/grants.tsv`: ${whole:,}, committed from {years[0]} to {years[1]}. "Committed" is the word of the foundation's own list.
{lines}- The six bars stand on one scale. The FDA's two are slivers because the sums are small. No bar is drawn longer than its sum.
- "Its foundation" is the private foundation that Congress set up beside the agency (`tables/the_three_laws.tsv`). It is not an agency of the government. "The agency itself" is the agency or a named part of it, such as an institute of the NIH.
- `page/CUT.png` is a cut from the foundation's own page of the grant, {cut['address']}. {cut['how']} The tint marks: "{cut['marked_words']}". The hash of the page and the place of the cut are in `page/CUT.json`. The purpose is the same, word for word, in `tables/grants.tsv`.
- That grant went to the FDA's foundation, for a fellow: ${int(g['usd']):,} over {g['months']} months. No paper read for this page shows that the fellow worked on pretomanid, the drug of the TB Alliance that the FDA approved in 2019. The dates of that review stand in `README.md` and `LIMITS.md` and are not on the card.
- The TB Alliance: ${other:,} in {len(rows(tables['tb_alliance_grants']))} grants (`tables/tb_alliance_grants.tsv`). It is not part of the large number.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
"""
