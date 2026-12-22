# The rules behind the card

- $393 million: sum of usd, 109 rows in tables/grants.tsv. Exactly $392,767,249.
- 109: rows in tables/grants.tsv. Exactly 109.
- 2008: the first year of committed in tables/grants.tsv.
- 2024: the last year of committed in tables/grants.tsv.
- $33 million: sum of usd, 1 row in tables/arabella.tsv, where tax_year is "2022". Exactly $33,114,389.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
