# The rules behind the card and the chart

- $10 million: sum of usd, 1 row in tables/grants.tsv, where on_the_card is "yes". Exactly $10,000,000.
- $35.8 million: sum of usd, 19 rows in tables/grants.tsv. Exactly $35,821,586.
- 19: rows in tables/grants.tsv. Exactly 19.
- 2005: the first year of committed in tables/grants.tsv.
- 2025: the last year of committed in tables/grants.tsv.
- $14.1 million: sum of committed, 1 row in tables/by_year.tsv, where year is "2006". Exactly $14,119,365.
- $855.0 million: sum of committed, 1 row in tables/other_clinton_names.tsv, where grantee is "Clinton Health Access Initiative Inc". Exactly $855,004,055.
- $74.8 million: sum of largest, 1 row in tables/other_clinton_names.tsv, where grantee is "Clinton Health Access Initiative Inc". Exactly $74,777,998.
- $11.5 million: sum of usd, 1 row in tables/other_grants_named.tsv, where grant_id is "OPP52790". Exactly $11,501,045.
- $4.4 million: sum of committed, 1 row in tables/other_clinton_names.tsv, where grantee is "Clinton Health Access Initiative (Kenya)". Exactly $4,438,224.
- $18.0 million: sum of committed, 1 row in tables/other_clinton_names.tsv, where grantee is "William J. Clinton Foundation". Exactly $18,004,640.
- $2.0 million: sum of committed, 1 row in tables/other_clinton_names.tsv, where grantee is "Clinton Global Initiative Inc.". Exactly $2,000,000.
- $25 million: sum of usd, 1 row in tables/other_grants_named.tsv, where grantee is "Duke University" and committed from 2007 and committed up to 2007. Exactly $25,000,000.
- $10 million: sum of usd, 1 row in tables/other_grants_named.tsv, where grantee is "Duke University" and committed from 2015 and committed up to 2015. Exactly $10,000,000.
- $30 million: sum of usd, 1 row in tables/other_grants_named.tsv, where grantee is "Smithsonian Institution" and committed from 2010 and committed up to 2010. Exactly $30,000,000.
- `page/CUT.png` is a cut from Gates Foundation, committed grants, the page of grant OPP1107585, https://www.gatesfoundation.org/about/committed-grants/2014/07/opp1107585. Whole lines, as an ordinary browser 760 points wide showed the page on December 21, 2026, nothing set anew. The tint marks: "for endowment support". The hash of the page and the place of the cut are in `page/CUT.json`.
- `CARD__v2.png`: `build/draw_card_v2.py` draws one bar for each row of `tables/by_year.tsv`, on one scale that begins at zero. Its words stand in `build/card_v2.json`.
- `build/make_tables.py LIST.csv OUT_FOLDER` makes by_year.tsv, other_clinton_names.tsv and other_grants_named.tsv from the foundation's download.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
