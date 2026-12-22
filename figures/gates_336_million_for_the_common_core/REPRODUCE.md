# The rules behind the card

- $336 million: sum of usd, 265 rows in tables/grants.tsv. Exactly $336,006,812.
- 265: rows in tables/grants.tsv. Exactly 265.
- 2008: the first year of committed in tables/grants.tsv.
- 2019: the last year of committed in tables/grants.tsv.
- 6: rows in tables/grants.tsv, where year is "2009". Exactly 6.
- 23: rows in tables/grants.tsv, where year is "2010". Exactly 23.
- 30: rows in tables/grants.tsv, where year is "2011". Exactly 30.
- 20: rows in tables/grants.tsv, where year is "2012". Exactly 20.
- 84: rows in tables/grants.tsv, where year is "2013". Exactly 84.
- 45: rows in tables/grants.tsv, where year is "2014". Exactly 45.
- 44: rows in tables/grants.tsv, where year is "2015". Exactly 44.
- 9: rows in tables/grants.tsv, where year is "2016". Exactly 9.
- 2: rows in tables/grants.tsv, where year is "2017". Exactly 2.
- The columns stand on one scale that begins at zero. No column is drawn higher than its number.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
