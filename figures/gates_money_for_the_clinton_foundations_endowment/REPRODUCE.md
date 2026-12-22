# The rules behind the card

- $10 million: sum of usd, 1 row in tables/grants.tsv, where on_the_card is "yes". Exactly $10,000,000.
- $35.8 million: sum of usd, 19 rows in tables/grants.tsv. Exactly $35,821,586.
- 19: rows in tables/grants.tsv. Exactly 19.
- $10 million: largest of usd, 19 rows in tables/grants.tsv. Exactly $10,000,000.
- 2005: the first year of committed in tables/grants.tsv.
- 2025: the last year of committed in tables/grants.tsv.
- `page/CUT.png` is a cut from Gates Foundation, committed grants, the page of grant OPP1107585, https://www.gatesfoundation.org/about/committed-grants/2014/07/opp1107585. Whole lines, as an ordinary browser 760 points wide showed the page on December 21, 2026, nothing set anew. The tint marks: "for endowment support". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
