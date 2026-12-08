# Limits

The notes and the foot of the figure, word for word (elements U.note0, U.note1, U.foot0 and U.foot1 of `record.tsv`):

- A division is where the foundation's list files a grant today; the list applies today's divisions to old grants as well. A grant filed under several divisions is divided equally among them; it is counted here once.
- Only the dollars filed under "U.S. Program" are shown; an organisation's grants filed under other divisions are not.
- Commitments are promises that can be paid over years, not payments. A grant record shows money and its stated purpose, not what anyone published.
- Source: Bill & Melinda Gates Foundation, Committed Grants (gatesfoundation.org/about/committed-grants), list updated 1 December 2026. Tables: github.com/kevinnbass/gates-foundation-media-grants; which grantees are news outlets is the author's classification; draft, not checked by a person.

The rules the tables were counted under:

- The list is the foundation's list of committed grants, downloaded with the heading line "Updated 1 December, 2026" and saved 2026-12-06 (`sources.tsv`). The foundation replaces the file over time; a later download can differ.
- An amount on the list is a commitment, a promise that can be paid over years. The list does not show what was paid.
- A media organisation is a listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media producer in `data/committed/grantee_classification.tsv`. The names drawn are that table's organisation names (column display_name, or brand where display_name is empty). One such name can group several names the list prints, and it can differ from the name the list prints; `grants.tsv` gives the grantee of each of the 144 grants as the list prints it.
- The 53 names drawn stand for 54 names the list prints. 37 of the 53 names drawn are not the name the list prints for the grantee. One drawn amount adds grants the list prints under two names: The WNET Group, $806,504, is 2 grants listed to "WNET" ($300,000) and 1 grant listed to "Educational Broadcasting Corp" ($506,504); the classification groups the two as two names of one broadcaster (`data/committed/grantee_classification.tsv`, column basis). The other 52 amounts are grants listed under one name.
- Lapham's Quarterly is printed in the tables with a typographic apostrophe (U+2019) in place of the straight one the figure draws.
- The division is a label of the list. The list applies today's divisions to old grants, so a division does not say which office made a grant, or when. "U.S. Program" does not say where the work was done.
- 13 of the 144 grants list two divisions each, "Global Policy and Advocacy" and "U.S. Program". Their dollars are divided equally among the divisions they list, and each of them is counted once in its organisation's number of grants. The 144 grants come to $72,909,330.00 on the list; $7,463,134.50 of that is counted under "Global Policy and Advocacy", not here.
- Amounts are drawn to the dollar, half up. One organisation's amount is not a whole dollar before rounding: The 74, $4,645,620.50, drawn as $4,645,621. The title's total is $65,446,195.50, drawn as $65,446,196; the 53 amounts as drawn add to $65,446,196.
- Organisations with equal dollars are in the order of the line on which the list first prints a grant of theirs (the list runs from the newest grant down): The 19th, then Institute for Nonprofit News, at $350,000; Mississippi Center for Investigative Reporting, Kindling Group, then Lapham's Quarterly, at $100,000.
- 26 of the 53 have other grants, or parts of grants, filed under other divisions; those dollars are not drawn (`rows.tsv`, column usd_on_the_whole_list).
- Bars are on one scale: $11,595,017 is 395 CSS pixels (987.5 pixels in the picture). A bar is never drawn shorter than 1.5 CSS pixels; FilmAid ($12,500) and Washington Association of Black Journalists ($10,000) are drawn at that length.
- A grant listed to a parent body or a host is counted where the classification groups that listed name under the organisation drawn, and not otherwise.
- Not shown: payments; why a grant was made; what any organisation covers or published; the grants' purposes (no purpose is quoted in this folder).
