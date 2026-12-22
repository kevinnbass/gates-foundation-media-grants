# The rules behind the card

- $501 million: sum of usd, 161 rows in tables/grants.tsv. Exactly $500,879,053.
- 161: rows in tables/grants.tsv. Exactly 161.
- 2006: the first year of committed in tables/grants.tsv.
- 2026: the last year of committed in tables/grants.tsv.
- $8,290,508: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-010687". Exactly $8,290,508.
- $5,652,657: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-060136". Exactly $5,652,657.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
