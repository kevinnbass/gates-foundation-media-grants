#!/usr/bin/env python3
"""Check the entry and reproduce the drawing in a new directory."""
import argparse
import csv
import hashlib
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE / "build"))
import check_tables


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def by(path, column):
    out = {}
    for row in rows(path):
        key = row[column]
        check(key and key not in out, f"Missing or repeated {column} in {path.name}")
        out[key] = row
    return out


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory():
    manifest = by(HERE / "MANIFEST.tsv", "path")
    have = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p != HERE / "MANIFEST.tsv"}
    check(set(manifest) == have, f"Inventory differs {sorted(have ^ set(manifest))}")
    for name, rec in manifest.items():
        f = HERE / name
        check(f.stat().st_size == int(rec["bytes"]) and digest(f) == rec["sha256"],
              f"Changed entry file {name}")
    check((HERE / "SHA256SUMS").read_text() == "".join(f"{digest(HERE / n)}  {n}\n" for n in ("figure.png", "README.md")),
          "Figure or page checksum differs")


def references():
    src = by(HERE / "sources.tsv", "source_id")
    pins = by(HERE / "input/pins.tsv", "path")
    check(len(src) == 7 and len(pins) == 6, "Source count")
    for key, entry in src.items():
        if key == "S1":
            continue
        check(pins[entry["address"]]["sha256"] == entry["sha256"], f"Source mismatch {key}")
    facts = by(HERE / "facts.tsv", "key")
    rec = by(HERE / "record.tsv", "id")
    claims = by(HERE / "claims.tsv", "id")
    check(len(rec) == 32 and len(claims) == 12, "Number of marks or claims")
    for key, row in rec.items():
        names = {v.strip() for v in row["facts"].split(";")}
        check(names and names <= facts.keys(), f"Fact reference {key}")
    for key, claim in claims.items():
        names = set(claim["facts"].split())
        check(names and names <= facts.keys(), f"Claim reference {key}")
        check(set(claim["elements"].split()) <= rec.keys(), f"Drawing reference {key}")
        for name in claim["other_records"].split():
            if name.startswith("S"):
                check(name in src, f"Source reference {name}")
    return rec, {k: v["value"] for k, v in facts.items()}, src


def examples(repo, facts, src):
    source, = rows(repo / "data/committed/SOURCE.tsv")
    check((source["sha256"], source["url"]) == (src["S1"]["sha256"], src["S1"]["address"]),
          "Download reference")
    rotary = "The Rotary Foundation of Rotary International"
    found = {}
    who = {"World Health Organization": "Switzerland",
           "World Health Organization Regional Office for Africa": "Congo",
           "World Health Organization Nigeria Country Office": "Nigeria"}
    counts = dict.fromkeys(who, 0)
    for row in rows(repo / "data/committed/grants_committed.tsv"):
        if "AFRICA" not in row["region_served"].split("|"):
            continue
        name = row["grantee"]
        if name == rotary:
            check((row["city"], row["state"], row["country"]) ==
                  ("Evanston", "Illinois", "United States"), "Rotary location")
            found[row["grant_id"]] = (int(row["amount_usd"]), row["region_served"])
        if name in who:
            check(row["country"] == who[name], f"Listed country for {name}")
            counts[name] += 1
    check(found == {"INV-010387": (1285210000, "AFRICA|AMERICA|ASIA|GLOBAL"),
                    "INV-068491": (13000000, "AFRICA"), "INV-058753": (360000, "AFRICA")},
          "Rotary examples")
    check(list(counts.values()) == [180, 75, 13], "WHO example counts")
    ranked = list(rows(HERE / "by_recipient.tsv"))
    for i, name in zip((3, 8, 9), who):
        row = ranked[i - 2]
        check((row["basis"], row["grantee"], row["country"]) == ("equal_split", name, who[name]),
              f"WHO reference {i}")
    for key, want in {
        "list.grants": "42796", "list.committed_usd": "105742498514",
        "equal_split.total.grants": "9042", "equal_split.us_europe.grants": "5540",
        "equal_split.africa.grants": "2903", "equal_split.us_europe.pct_1": "65.8",
        "africa_only.total.grants": "6199", "africa_only.us.usd": "8138320855.00",
        "africa_only.africa.usd": "7087496232.00", "africa_only.us_europe.pct_1": "58.4",
        "africa_only.africa.pct_1": "36.5", "whole_list.us_europe.pct_1": "83.2",
        "whole_list.africa.pct_1": "7.6", "full_grant.us_europe.pct_1": "73.1",
        "full_grant.africa.pct_1": "20.6", "gr4_split.africa.pct_1": "50.3",
        "gr4_split.us_europe.pct_1": "48.7"}.items():
        check(facts[key] == want, f"Number differs {key}")


def compare_marks(rec, drawn, layout):
    check(set(rec) == set(drawn) == set(layout), "Element list differs")
    for k, row in rec.items():
        actual = drawn[k]
        for orig, new in (("text", "text_as_drawn"), ("value", "mark_value"),
                          ("facts", "facts"), ("image", "image"), ("kind", "kind")):
            check(row[orig] == actual[new], f"Drawn {new} differs at {k}")
        if row["kind"] == "bar":
            box = layout[k]
            check(int(box["left"]) == 934 and int(box["right"]) - 934 ==
                  round(2 * (1820 - 934) * F(row["value"])), f"Bar width {k}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=HERE.parents[1])
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--out", type=Path, help="New directory outside the entry")
    choice.add_argument("--self-test", action="store_true", help="Expect a mismatch and exit 1")
    a = p.parse_args()
    try:
        inventory()
        rec, facts, src = references()
        drawn = by(HERE / "elements.tsv", "element_id")
        layout = by(HERE / "layout.tsv", "element_id")
        if a.self_test:
            drawn["big"]["text_as_drawn"] = "65.9%"
        compare_marks(rec, drawn, layout)
        if a.self_test:
            print("Control was not rejected")
            return 2
        dest = a.out.resolve()
        check(not dest.exists() and not dest.is_relative_to(HERE), "Use a new directory outside this entry")
        check_tables.verify(a.repo)
        examples(a.repo, facts, src)
        from build import narrative, render, write
        marks = narrative(facts)
        dest.mkdir()
        write(dest / "record.tsv", "id image kind text value facts", marks)
        render(marks, dest)
        for name in ("record.tsv", "elements.tsv", "layout.tsv", "figure.png"):
            check((dest / name).read_bytes() == (HERE / name).read_bytes(), f"Rebuild differs {name}")
        print("REPRODUCED  32 picture elements, 12 claim references and the complete figure")
        return 0
    except (ArithmeticError, KeyError, ValueError, OSError, ImportError, csv.Error) as e:
        print(f"NOT REPRODUCED  {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
