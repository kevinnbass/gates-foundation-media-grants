# The rules behind the card

- $190 million: sum of usd, 105 rows in tables/grants.tsv. Exactly $189,789,623.
- 105: rows in tables/grants.tsv. Exactly 105.
- $109 million: sum of usd, 47 rows in tables/grants.tsv, where reinvented is "yes". Exactly $108,796,183.
- 47: rows in tables/grants.tsv, where reinvented is "yes". Exactly 47.
- $81 million: sum of usd, 58 rows in tables/grants.tsv, where reinvented is "no". Exactly $80,993,440.
- 2011: the first year of committed in tables/grants.tsv.
- 2025: the last year of committed in tables/grants.tsv.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
