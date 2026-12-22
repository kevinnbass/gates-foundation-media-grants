# The rules behind the card

- $86 million: sum of usd, 28 rows in tables/grants.tsv, where only_bananas is "yes". Exactly $85,663,908.
- 28: rows in tables/grants.tsv, where only_bananas is "yes". Exactly 28.
- $159,512,836: sum of usd, 40 rows in tables/grants.tsv. Exactly $159,512,836.
- 40: rows in tables/grants.tsv. Exactly 40.
- $29,848: sum of usd, 1 row in tables/grants.tsv, where grant_id is "OPP1091256". Exactly $29,848.
- 2005: the first year of committed in tables/grants.tsv.
- 2026: the last year of committed in tables/grants.tsv.
- `page/CUT.png` is a cut from Gates Foundation, grant OPP1091256, https://www.gatesfoundation.org/about/committed-grants/2013/08/opp1091256. Whole lines, as an ordinary browser 760 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "strategies for banana and plantain improvement". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
