#!/usr/bin/env python3
"""Redraw the Africa figure and the record of its marks from facts.tsv."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
import argparse
import csv

from PIL import Image, ImageDraw, ImageFont, features

BASE = Path(__file__).resolve().parent
W, H, M = 3000, 3410, 144
RIGHT = W - M
STYLE = dict(paper="#faf9f5", ink="#141413", secondary="#4a4843", muted="#77736a",
             accent="#c96442", rust="#9a3e20", faint="#eeebe2", rule="#e1dcd0",
             title="newsreader.woff2", body="inter.woff2")

def require(test, message):
    if not test:
        raise ValueError(message)

def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def write(path, names, rows):
    with path.open("x", encoding="utf-8", newline="") as fp:
        wr = csv.writer(fp, delimiter="\t", lineterminator="\n")
        wr.writerow(names.split())
        wr.writerows(rows)

def rounding(value, digits):
    x = Fraction(value)
    return (Decimal(x.numerator) / Decimal(x.denominator)).quantize(
        Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)

def narrative(f):
    def amt(key):
        return "$" + str(rounding(Fraction(f[key + ".usd_exact"]) / 10**9, 2))
    def pct(key):
        result = str(rounding(Fraction(f[key + ".share_exact"]) * 100, 1))
        require(result == f[key + ".pct_1"], key)
        return result + "%"
    def n(key):
        return format(int(f[key]), ",")
    e = "equal_split."
    require(f["list.updated"] == "Updated 1 December, 2026", "saved list date changed")
    groups = ["us", "africa", "europe", "other", "unknown"]
    total = Fraction(f[e + "total.usd_exact"])
    require(sum(Fraction(f[e + k + ".usd_exact"]) for k in groups) == total, "groups")
    require(sum(int(f[e + k + ".grants"]) for k in groups) == int(f[e+"total.grants"]), "grants")
    require(sum(Fraction(f[e + k + ".usd_exact"]) for k in ("us", "europe"))
            == Fraction(f[e + "us_europe.usd_exact"]), "regional sum")
    for k in groups + ["us_europe"]:
        require(Fraction(f[e+k+".share_exact"]) * total == Fraction(f[e+k+".usd_exact"]), k)
    data = []
    def item(name, kind, text, *keys, value=""):
        require(all(k in f for k in keys), str(keys))
        data.append([name, 1, kind, text, value, "; ".join(keys)])
    item("source", "label", "GATES FOUNDATION", "list.updated")
    item("date", "label", "LIST UPDATED DEC. 1, 2026", "list.updated")
    item("head", "title", "Grants to serve Africa", e+"total.grants")
    item("scope", "sentence", n(e+"total.grants")+" of "+n("list.grants")+" grants list Africa as a region served.",
         e+"total.grants", "list.grants")
    item("split", "sentence", "I split each grant equally among its listed regions.", e+"total.usd_exact")
    item("big", "number", pct(e+"us_europe"), e+"us_europe.share_exact",e+"us_europe.pct_1")
    item("sum", "label", "of the "+amt(e+"total")+" billion I counted for Africa", e+"total.usd_exact")
    item("where1", "label", "was committed to grantees listed in", e+"us_europe.usd_exact")
    item("where2", "label", "the United States or Europe.", e+"us_europe.usd_exact")
    item("location", "column", "GRANTEE LOCATION", e+"total.grants")
    item("zero", "scale", "0", e+"total.share_exact")
    item("half", "scale", "50%", e+"total.share_exact")
    item("dollars", "column", "BILLIONS", e+"total.usd_exact")
    item("share", "column", "SHARE", e+"total.share_exact")
    for group, title in [("us","United States"), ("africa","Africa"), ("europe","Europe")]:
        key = e+group
        item(group+"_name", "row", title, key+".grants")
        item(group+"_amount", "value", amt(key), key+".usd_exact")
        item(group+"_pct", "value", pct(key), key+".share_exact", key+".pct_1")
        item(group+"_bar", "bar", "", key+".share_exact", value=f[key+".share_exact"])
    item("other", "sentence", "Other listed countries account for "+pct(e+"other")+".", e+"other.share_exact")
    item("unknown", "sentence", n(e+"unknown.grants")+" of the "+n(e+"total.grants")+" omit the country ("+pct(e+"unknown")+" of the dollars).",
         e+"unknown.grants", e+"total.grants", e+"unknown.share_exact")
    item("all1", "sentence", "On the full list, grantees in the U.S. or Europe", "whole_list.total.usd_exact")
    item("all2", "sentence", "account for "+pct("whole_list.us_europe")+" of dollars, those in Africa "+pct("whole_list.africa")+".",
         "whole_list.us_europe.share_exact", "whole_list.africa.share_exact")
    item("limit", "sentence", "A grantee’s country does not tell us where the money was spent.", "list.grants")
    item("credit", "source", "Source  ·  Gates Foundation, Committed Grants  ·  My calculation", "list.updated")
    return data

@lru_cache(maxsize=30)
def face(family, weight, size):
    require(size >= 70, "small type")
    f = ImageFont.truetype(str(BASE/"fonts"/STYLE[family]), size)
    f.set_variation_by_axes([weight, 36] if family=="title" else [14, weight])
    return f

def render(rows, out):
    require(features.check("raqm"), "Pillow with libraqm is required")
    page = Image.new("RGB", (W,H), STYLE["paper"])
    pen = ImageDraw.Draw(page)
    records = {r[0]:r for r in rows}
    require(len(records)==len(rows), "duplicate element")
    cells, boxes = [], []
    def register(key, box):
        a,b,c,d = box
        require(a>=M-10 and c<=RIGHT+10 and b>0 and d<=H-65 and c>a and d>b, f"{key} leaves the page {box}")
        for prior, (i,j,k,l) in boxes:
            require(c<=i or d<=j or a>=k or b>=l, f"{key} overlaps {prior}")
        boxes.append((key,box))
        cells.append(records[key])
    def line(key, x, y, size, weight, colour="ink", family="body", right=False):
        label = records[key][3]
        f = face(family,weight,size)
        opts = {"font":f,"anchor":"rt" if right else "lt","features":["tnum"] if family=="body" else []}
        box = pen.textbbox((x,y),label,**opts)
        register(key,box)
        pen.text((x,y), label, fill=STYLE[colour], **opts)
    def rule(y):
        pen.rectangle((M,y,RIGHT-1,y+3),fill=STYLE["rule"])
    line("source", M, 118, 74, 700, "secondary")
    line("date", RIGHT, 118, 74, 600, "muted",right=True)
    rule(236)
    line("head", M, 330, 251, 650, family="title")
    line("scope", M, 637, 103, 530)
    line("split", M, 775, 101, 420, "secondary")
    pen.rectangle((M,996,M+19,1767),fill=STYLE["accent"])
    line("big", M+92, 993, 466, 650, family="title")
    line("sum", M+100, 1424, 108, 560)
    line("where1", M+100, 1557, 108, 560)
    line("where2", M+100, 1691, 108, 700, "rust")
    line("location", M, 1918, 72, 620, "muted")
    line("zero", 934, 1918, 72, 550, "muted")
    line("half", 1820, 1918, 72, 550, "muted",right=True)
    line("dollars", 2315, 1918, 72, 620, "muted",right=True)
    line("share", RIGHT, 1918, 72, 620, "muted",right=True)
    for i, k in enumerate(["us","africa","europe"]):
        y=2068+146*i
        rule(y-51)
        paint = "ink" if k=="africa" else "rust"
        line(k+"_name", M,y,90,590)
        line(k+"_amount",2315,y,91,580,right=True)
        line(k+"_pct",RIGHT,y,91,700,paint,right=True)
        key=k+"_bar"
        share=Fraction(records[key][4])
        require(0<share<=Fraction(1,2), "outside chart range")
        left, end=934,1820
        width=round((end-left)*share*2)
        area=(left,y+15,left+width,y+62)
        register(key,area)
        pen.rectangle((left,y+37,end-1,y+40),fill=STYLE["rule"])
        pen.rectangle((left,y+15,left+width-1,y+61),fill=STYLE["ink" if k=="africa" else "accent"])
    rule(2464)
    line("other",M,2510,82,460,"secondary")
    line("unknown",M,2620,82,460,"secondary")
    line("all1",M,2780,92,600)
    line("all2",M,2900,92,600)
    rule(3058)
    line("limit",M,3119,78,600,"secondary")
    line("credit",M,3232,76,450,"muted")
    require(sorted(cells)==sorted(rows), "missing element")
    write(out/"elements.tsv","element_id image kind text_as_drawn mark_value facts",cells)
    write(out/"layout.tsv","element_id left top right bottom",[[key,*bounds]for key,bounds in boxes])
    page.save(out/"figure.png",compress_level=7)
    for width in [1200,430,390]:
        page.resize((width,round(width*H/W)),Image.Resampling.LANCZOS).save(out/f"preview_{width}.png")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new directory")
    parser.add_argument("--facts", type=Path, default=BASE.parent/"facts.tsv")
    parser.add_argument("--record",type=Path,help="compare against an existing record")
    args=parser.parse_args()
    data = read(args.facts)
    facts = {r["key"]:r["value"] for r in data}
    require(len(data)==len(facts), "repeated key")
    rows = narrative(facts)
    args.out.mkdir(parents=True,exist_ok=False)
    write(args.out/"record.tsv","id image kind text value facts",rows)
    if args.record:
        require(args.record.read_bytes()==(args.out/"record.tsv").read_bytes(),"record differs")
    render(rows,args.out)

if __name__=="__main__":
    main()

