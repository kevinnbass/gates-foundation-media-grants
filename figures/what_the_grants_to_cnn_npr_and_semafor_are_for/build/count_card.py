"""What the card says, counted from tables/grants.tsv and held against tables/newsrooms.tsv. The purposes are the words of the foundation's own list."""
from words import fixed, need, rows, text

TABLES = ("grants", "newsrooms")
# newsroom, the grant whose purpose stands on the card, the words shown of it
SHOWN = [("CNN", "INV-004478", "to report on gender equality with a particular focus on least developed countries"),
         ("NPR", "INV-055779", "to support NPR's ongoing coverage of global health and development issues"),
         ("Semafor", "INV-104759", "to convene events focused on sustainable digital financial infrastructure for Africa")]
MONTHS = "January February March April May June July August September October November December".split()


def month(text_):
    y, m = text_.split("-")
    return f"{MONTHS[int(m) - 1]} {y}"


def money(usd):
    """One decimal under ten million, none above."""
    return f"${fixed(usd / 10**6, '.1' if usd < 10**7 else '1')} million"


def quoted(purpose, words):
    """The words in quotation marks, with dots where the line of the list goes on before or behind them."""
    need(purpose.count(words) == 1, "not the words of the list")
    before, behind = purpose.split(words)
    return "“" + ("... " if before.strip() else "") + words.replace("'", "’") + (" ..." if behind.strip(" .") else "") + "”"


def sums(tables):
    grants, listed = rows(tables["grants"]), {r["newsroom"]: r for r in rows(tables["newsrooms"])}
    need(len({g["grant_id"] for g in grants}) == len(grants), "a grant twice")
    out = []
    for name, shown, words in SHOWN:
        own = sorted((g for g in grants if g["newsroom"] == name), key=lambda g: g["date_committed"])
        total = sum(int(g["amount_usd"]) for g in own)
        need((len(own), total, own[0]["date_committed"], own[-1]["date_committed"]) == (int(listed[name]["grants"]), int(listed[name]["committed_usd"]), listed[name]["first"], listed[name]["last"]), "the count differs from tables/newsrooms.tsv")
        need(len({g["grantee_as_printed"] for g in own}) == 1 and own[-1]["grant_id"] == shown, "the purpose shown is not that of the newest grant")
        out.append(dict(name=name, grants=own, total=total, words=words, newest=own[-1]))
    need(sum(len(o["grants"]) for o in out) == len(grants), "a grant of another newsroom")
    return out


def card(tables, pictures=None):
    data = sums(tables)
    made = []
    for o in data:
        n, new = len(o["grants"]), o["newest"]
        first, last = month(o["grants"][0]["date_committed"]), month(new["date_committed"])
        small = [f"{new['grantee_as_printed']} · {n} grant{'s' if n > 1 else ''} · {first}{f' to {last}' if n > 1 else ''}"]
        if n > 1:
            small.append(f"The words are those of the newest grant, {last}, {money(int(new['amount_usd']))} of the {money(o['total'])}.")
        made.append(dict(name=o["name"], value=money(o["total"]), usd=o["total"], purpose=quoted(new["purpose_as_printed"], o["words"]), small=small))
    return [text("What the Gates Foundation’s grants to three newsrooms are for", 80, (150, 130), face="serif", lines=2),
            dict(kind="grants", rows=made, full=max(m["usd"] for m in made), gap=62, after=60), dict(kind="rule", after=44),
            text("The foundation’s own list, updated Dec. 1, 2026. Committed, can be paid over several years. CNN and NPR name the foundation as a funder themselves.", 0, (76, 72), color="body", lines=2)]


ALT = "Three newsrooms one below the other, each with its sum, a bar on one scale and the purpose in the words of the foundation's list."


def rules(tables, pictures=None):
    lines = ""
    for o in sums(tables):
        lines += f"- {o['name']}: {len(o['grants'])} grant{'s' if len(o['grants']) > 1 else ''} to \"{o['newest']['grantee_as_printed']}\", ${o['total']:,}. The words on the card are from grant {o['newest']['grant_id']}, ${int(o['newest']['amount_usd']):,}, whose whole purpose reads: \"{o['newest']['purpose_as_printed']}\"\n"
    return f"""# The rules behind the card

- Every sum is money committed, as the foundation's own list prints it. All {sum(len(o['grants']) for o in sums(tables))} grants with their purposes are in `tables/grants.tsv`.
{lines}- Three dots mark where the purpose goes on before or behind the words shown. The words are always those of the newest grant.
- The three bars are the three sums on one scale. Sums under ten million have one decimal, NPR's is rounded to the million.

`build/count.py --check` adds up the table. `build/redraw.py` counts it again with the rules in `build/count_card.py`, draws the card and compares.
"""
