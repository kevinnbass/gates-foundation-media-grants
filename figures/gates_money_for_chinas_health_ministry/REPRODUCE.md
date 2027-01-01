# The rules behind the card

- $77 million: sum of usd, 14 rows in tables/grants.tsv. Exactly $77,377,070.
- 14: rows in tables/grants.tsv. Exactly 14.
- $71.3 million: sum of usd, 8 rows in tables/grants.tsv, where who is "the ministry". Exactly $71,317,789.
- 8: rows in tables/grants.tsv, where who is "the ministry". Exactly 8.
- $6.1 million: sum of usd, 6 rows in tables/grants.tsv, where who is not "the ministry". Exactly $6,059,281.
- 6: rows in tables/grants.tsv, where who is not "the ministry". Exactly 6.
- $150,000: sum of usd, 1 row in tables/grants.tsv, where grant_id is "OPP1180271". Exactly $150,000.
- $59.7 million: sum of usd, 3 rows in tables/grants.tsv, where grant_id is one of "OPP49277", "OPP51914", "INV-006543". Exactly $59,676,349.
- 2007: the first year of committed in tables/grants.tsv.
- 2023: the last year of committed in tables/grants.tsv.
- $1,500,000: sum of usd, 1 row in tables/research_center.tsv, where grant_id is "INV-010119". Exactly $1,500,000.
- $89,728: sum of usd, 1 row in tables/research_center.tsv, where grant_id is "INV-009826". Exactly $89,728.
- $78,966,798: all plus research_large plus research_small. Exactly $78,966,798.
- `page/CUT.png` is a cut from Gates Foundation, committed grants, the page of grant OPP1180271, https://www.gatesfoundation.org/about/committed-grants/2017/08/opp1180271. Whole lines, as an ordinary browser 760 points wide showed the page on December 21, 2026, nothing set anew. The tint marks: "a more effective development partner for Belt and Road Initiative related countries". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
