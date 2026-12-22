# The rules behind the card

- $18 million: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-009917". Exactly $18,101,476.
- $21,655,864: sum of usd, 3 rows in tables/grants.tsv. Exactly $21,655,864.
- 3: rows in tables/grants.tsv. Exactly 3.
- `page/CUT.png` is a cut from Gates Foundation, grant INV-009917, https://www.gatesfoundation.org/about/committed-grants/2015/10/inv-009917. Whole lines, as an ordinary browser 760 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "cattle artificial insemination (AI)". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
