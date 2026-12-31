# The Gates Foundation committed $10 million to the Clinton Foundation for its endowment

![One large number, $10 million, committed in July 2014, over a cut from the Gates Foundation's own page of the grant with the purpose "for endowment support"](CARD.png)

In July 2014 the Gates Foundation committed $10,000,000 to the Bill, Hillary & Chelsea Clinton Foundation. The whole purpose on its own list is "for endowment support". This grant is one of 19 grants to that foundation on the list, $35.8 million together from 2005 to 2025.

Hillary Clinton "joined the charity's board in 2013 after stepping down as secretary of state" ([The Chronicle of Philanthropy](https://www.philanthropy.com/news/hillary-clinton-leaves-foundation-as-white-house-bid-starts/)) and left it on April 12, 2015, the day she [announced](https://www.presidency.ucsb.edu/documents/video-remarks-announcing-candidacy-for-president-1) that she was running for president.

## All 19 grants, year by year

![Bars by year of the 19 grants, $35.8 million together. 2014 is marked: one grant, $10 million, for endowment support](CARD__v2.png)

[The chart in words](ALT__v2.txt) · [the years as a table](tables/by_year.tsv)

2006 has the longest bar: $14.1 million in three grants. The chart counts one name on the list, the Bill, Hillary & Chelsea Clinton Foundation. Other bodies with Clinton in their name had grants of their own: $855.0 million went to the Clinton Health Access Initiative Inc alone, in single grants of up to $74.8 million.

## The grants, by size

| Committed | Sum | Purpose on the list |
| --- | ---: | --- |
| 2014-07 | $10,000,000 | for endowment support |
| 2006-10 | $8,361,840 | to enable ongoing supply of affordable first-line HIV/AIDS medicines to developing countries and to share the Clinton Foundation's technique and expertise |
| 2006-11 | $5,257,525 | to bring quality prevention, care and treatment to people living with HIV/AIDS and to improve health systems in resource-poor settings |
| 2009-11 | $3,400,000 | to increase access to HIV/AIDS treatment in developing countries by optimizing funding to improve health systems and establishing new models of care |
| 2009-11 | $2,230,617 | to improve the delivery of global health interventions by enhancing the quality of decisions through the application of quantitative tools and methods |
| 2007-10 | $971,459 | to test new models of improving access to ACTs in private sector outlets through a pilot program in rural Tanzania |
| 2005-03 | $750,000 | for general operating support |
| 2005-09 | $750,000 | to bring quality care and treatment to people living with HIV/AIDS and to improve health systems in resource-poor setting |
| 2005-08 | $500,000 | to facilitate a summit of global leaders to identify solutions to some of the world's most pressing problems |
| 2006-07 | $500,000 | to bring together a community of global leaders to devise and implement innovative solutions to the world's most pressing challenges in the areas of poverty, religion, energy and global health |
| 2009-09 | $500,000 | to support the 2009 Clinton Global Initiative |
| 2010-08 | $500,000 | to support the 2010 Clinton Global Initiative |
| 2011-09 | $500,000 | to support the 2011 Clinton Global Initiative |
| 2008-09 | $493,000 | to support the fourth Clinton Global Initiative conference |
| 2010-04 | $313,145 | to convene a conference of scientific experts to review and prioritize opportunities for technical interventions that will lead to reductions in commodity spending for the treatment of HIV/AIDS in emerging markets |
| 2007-09 | $247,000 | to support the third Clinton Global Initiative Conference |
| 2007-09 | $247,000 | to support the third Clinton Global Initiative Conference |
| 2025-11 | $200,000 | to provide general operating support |
| 2016-09 | $100,000 | To provide general operating support to the Clinton Global Initiative Annual Meeting |

- **The tables behind the card and the chart:**
  - [grants.tsv](tables/grants.tsv): all 19 grants to the Bill, Hillary & Chelsea Clinton Foundation, the endowment grant marked in the last column
  - [by_year.tsv](tables/by_year.tsv): the same 19 grants added up by year, the bars of the chart
  - [other_clinton_names.tsv](tables/other_clinton_names.tsv): the four other bodies with Clinton in their name on the list, not counted in the 19
  - [other_grants_named.tsv](tables/other_grants_named.tsv): the single grants to others that [LIMITS.md](LIMITS.md) names
  - [words.tsv](tables/words.tsv): the words quoted on this page and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, committed grants, the same download two weeks later, "Updated 15 December, 2026": the chart by year and the other names. The 19 grants are the same on both: https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant OPP1107585: https://www.gatesfoundation.org/about/committed-grants/2014/07/opp1107585
  - The Chronicle of Philanthropy, "Hillary Clinton Leaves Foundation as White House Bid Starts", April 2015: https://www.philanthropy.com/news/hillary-clinton-leaves-foundation-as-white-house-bid-starts/
  - The American Presidency Project, Video Remarks Announcing Candidacy for President, April 12, 2015: https://www.presidency.ucsb.edu/documents/video-remarks-announcing-candidacy-for-president-1
  - The Chronicle of Philanthropy, "Clintons Hit $200-Million in Endowment Drive for Foundation", June 2014: https://www.philanthropy.com/news/clintons-hit-200-million-in-endowment-drive-for-foundation/
- **What it does not show:** that anything was asked or given in return, or that the grant had to do with the campaign. The dates stand beside each other, and the list gives no reason beyond "for endowment support". See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page and of the chart again from the tables, apart from the programs that drew them. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card and the chart again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
python3 -IB build/draw_card_v2.py OUT.png
```

`redraw.py` checks every file against `MANIFEST.sha256`, makes the numbers, the card, the chart and this page again and compares them. The last line is `redraw: PASS`. `draw_card_v2.py` draws the chart alone. It needs no other folder and no network. Both were drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow a picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
