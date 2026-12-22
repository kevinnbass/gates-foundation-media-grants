# The rules behind the card

- 268: rows in tables/grants.tsv, where says_girls is "yes". Exactly 268.
- 10: rows in tables/grants.tsv, where says_boys is "yes". Exactly 10.
- 4: rows in tables/grants.tsv, where says_girls is "yes" and says_boys is "yes". Exactly 4.
- $809,724,609: sum of usd, 268 rows in tables/grants.tsv, where says_girls is "yes". Exactly $809,724,609.
- $6,828,424: sum of usd, 10 rows in tables/grants.tsv, where says_boys is "yes". Exactly $6,828,424.
- 6: rows in tables/the_ten.tsv, where since_december_2006 is "yes". Exactly 6.
- 273: rows in tables/grants.tsv, where says_girl_or_girls is "yes". Exactly 273.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
