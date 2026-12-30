# Gates grants back "progressive" ideas and pitch foreign aid to "conservatives"

The Gates Foundation's own list has 42,864 grants. In three of them "progressive" describes the people or ideas that the money supports: $1,900,561, from 2005 to 2014. In four of them "conservative" describes an audience to be won for foreign aid: $2,794,466, from 2022 to 2025.

![Gates grants back "progressive" ideas and pitch foreign aid to "conservatives"](CARD.png)

## The rows behind it

- [EVIDENCE.tsv](EVIDENCE.tsv): every word and number on the card, the exact words of its source, the address and the place in it.
- [tables/foot_grants.tsv](tables/foot_grants.tsv): the grants named in the foot
- [tables/other_progressive.tsv](tables/other_progressive.tsv): the five grants left out, and why
- [tables/sums.tsv](tables/sums.tsv): the sums on the card
- [tables/the_seven.tsv](tables/the_seven.tsv): the seven grants with the whole purpose and the address of each

## What stands against it

The same list stands alone in [LIMITS.md](LIMITS.md).

- The American Enterprise Institute, a conservative think tank, has 22 grants for $10,644,559, three of them for "original research and analysis".
- The Center for American Progress got 17 more grants after April 2014. The word "progressive" stopped. The money didn't.
- Kyle House Group also had grants in 2015 and 2017 to "educate policymakers", with no side named.
- Five more grants use "progressive" for something else (a pump, a reactor, a student's pace, talks on STEM education, a faith-based approach to sanitation). They are in tables/other_progressive.tsv.
- The amounts are committed, which is not the same as paid. Only the purposes were searched, not the names of the grantees.

## Sources

- Gates Foundation, list of committed grants, updated Dec. 15, 2026: https://www.gatesfoundation.org/about/committed-grants/download
- The foundation's page of each grant: in the column "address" of tables/the_seven.tsv and tables/foot_grants.tsv

We link the pages and don't copy them here. `SOURCES_SHA256.txt` has the sum of each copy we read.

## Make it again

Python 3 with Pillow. The programs in `code/` read the saved sources from a folder `papers/`: save the pages above there under the names in `SOURCES_SHA256.txt`. The type is Source Serif and Inter Tight or any close pair, in `fonts/`. Then `python3 -I code/count.py`, `code/draw.py`, `code/check.py`. `count.py` counts the list again.
