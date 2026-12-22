# The rules behind the card

- $8.3 million: sum of usd, 8 rows in tables/grants.tsv. Exactly $8,297,168.
- 8: rows in tables/grants.tsv. Exactly 8.
- $1,970,000: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-109996". Exactly $1,970,000.
- 2002: the first year of committed in tables/grants.tsv.
- 2026: the last year of committed in tables/grants.tsv.
- `page/CUT.png` is a cut from Gates Foundation, committed grants, the page of grant INV-109996, https://www.gatesfoundation.org/about/committed-grants/2026/11/inv-109996. Whole lines, as an ordinary browser 760 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "supporting a multi-stakeholder platform". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
