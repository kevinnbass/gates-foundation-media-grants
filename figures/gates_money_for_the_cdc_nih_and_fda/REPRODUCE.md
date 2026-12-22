# The rules behind the card

- The large number is all 198 grants of `tables/grants.tsv`: $919,116,825, committed from 1999 to 2026. "Committed" is the word of the foundation's own list.
- NIH: $541,780,579 to its foundation, $121,737,519 to the agency itself.
- CDC: $216,202,047 to its foundation, $35,245,650 to the agency itself.
- FDA: $1,160,101 to its foundation, $2,990,929 to the agency itself.
- The six bars stand on one scale. The FDA's two are slivers because the sums are small. No bar is drawn longer than its sum.
- "Its foundation" is the private foundation that Congress set up beside the agency (`tables/the_three_laws.tsv`). It is not an agency of the government. "The agency itself" is the agency or a named part of it, such as an institute of the NIH.
- `page/CUT.png` is a cut from the foundation's own page of the grant, https://www.gatesfoundation.org/about/committed-grants/2014/10/opp1118304. Whole lines, as an ordinary browser 760 points wide showed the page on December 21, 2026, nothing set anew. The tint marks: "a mid- to senior-level Fellow in the relevant FDA review division". The hash of the page and the place of the cut are in `page/CUT.json`. The purpose is the same, word for word, in `tables/grants.tsv`.
- That grant went to the FDA's foundation, for a fellow: $315,866 over 28 months. No paper read for this page shows that the fellow worked on pretomanid, the drug of the TB Alliance that the FDA approved in 2019. The dates of that review stand in `README.md` and `LIMITS.md` and are not on the card.
- The TB Alliance: $549,745,731 in 22 grants (`tables/tb_alliance_grants.tsv`). It is not part of the large number.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
