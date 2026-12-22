# The Gates Foundation committed $5.1 billion to K-12 education, and every name on the grants is an organization

![Whose name is on the gift? The ten largest names on the Gates Foundation's K-12 grants](CARD.png)

What is here: [every grant](tables/GRANTS.tsv), [every name, largest first](tables/GRANTEES.tsv), [the totals](tables/TOTALS.tsv), [the sources](sources.tsv) and [what this does not show](LIMITS.md).

The Gates Foundation's list of committed grants, as downloaded with the date of December 1, 2026, has 3,699 grants with "K-12 Education" among their topics. They come to $5,083,176,367, from May 2002 to November 2026, and they are committed to 1,112 names, 1,101 of them in the United States. Joined over small differences in spelling it is 1,108. All of them are organizations. None is a person.

| | Name on the grant | Place | Committed |
| ---: | --- | --- | ---: |
| 1 | Council of Chief State School Officers | Washington, D.C. | $110,278,841 |
| 2 | New Venture Fund | Washington, D.C. | $93,355,208 |
| 3 | Khan Academy Inc. | Mountain View, California | $89,666,686 |
| 4 | Shared Learning Collaborative, LLC | Atlanta, Georgia | $87,333,334 |
| 5 | Hillsborough County Public Schools | Tampa, Florida | $85,447,153 |
| 6 | Shelby County Schools | Memphis, Tennessee | $84,982,475 |
| 7 | Advanced Education Research & Development Fund | Oakland, California | $75,297,847 |
| 8 | The Education Trust Inc. | Washington, D.C. | $71,030,815 |
| 9 | Southern Regional Education Board | Atlanta, Georgia | $67,445,873 |
| 10 | TNTP | New York, New York | $63,336,823 |

On December 21, 2026 the U.S. Treasury's Trump Accounts page wrote: "Two shares of SpaceX stock have been deposited into more than 9 million accounts". The shares were donated by Elon Musk and SpaceX to children's claimed accounts.

`tables/GRANTS.tsv` has the 3,699 grants as the foundation's list prints them, `tables/GRANTEES.tsv` the 1,112 names, `tables/TOTALS.tsv` the counts. The last two are made by `build/count.py`:

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. The whole list of 42,796 grants is in this repository, [data/committed/grants_committed.tsv](../../data/committed/grants_committed.tsv). Give its path to the script and it counts from there.

RECOUNT.tsv repeats the numbers on the card, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
