# The Gates Foundation committed $18 million to doorstep artificial insemination for cows, "AI" on its own page

![One large number, $18 million, over a cut from the Gates Foundation's own page of the grant](CARD.png)

In October 2015 the Gates Foundation committed $18,101,476 to Land O'Lakes Venture37. The purpose on its page: "to establish sustainable channels for more efficient and effective private and public sector-led doorstep delivery of cattle artificial insemination (AI) and related dairy cattle development services to farmers in Ethiopia and Tanzania".

With two smaller grants that name artificial insemination of cattle it is $21,655,864 in 3 grants.

| Committed | Sum | Grantee | Purpose on the list |
| --- | ---: | --- | --- |
| 2015-10 | $18,101,476 | Land O'Lakes Venture37 | to establish sustainable channels for more efficient and effective private and public sector-led doorstep delivery of cattle artificial insemination (AI) and related dairy cattle development services to farmers in Ethiopia and Tanzania |
| 2025-10 | $3,254,498 | Expedite Animal Health, Inc | To provide remote dairy farms in LMICs access to Artificial Insemination services that will improve their herds and incomes |
| 2014-10 | $299,890 | Land O' Lakes International Development Fund | to create a report that explores the potential for private-sector investment in artificial insemination of cows, with the goal of getting more productive animals into the hands of farmers in East Africa and boosting their incomes |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): the 3 grants
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant INV-009917: https://www.gatesfoundation.org/about/committed-grants/2015/10/inv-009917
- **What it does not show:** how many calves were born. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
