# $65,446,196 of the Gates Foundation's grants to media organizations is filed under its "U.S. Program", and the largest share is Education Week's

![53 media organizations as bars, largest first, with the dollars filed under the division "U.S. Program": Education Week $11,595,017, EdSource $6,797,354, EdSurge $6,022,358, The 74 $4,645,621. A small square marks each as a news outlet, a journalism organization or another media producer](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) files each grant under a division. 144 grants to 53 media organizations are filed under "U.S. Program", 11.4% of all that the list has for media. 29 of them are news outlets, 7 journalism organizations and 17 other media producers.

## What the record shows

The first twelve of the 53, by the dollars filed under that division:

|  | Organization | Class | Grants | Committed |
| ---: | --- | --- | ---: | ---: |
| 1 | Education Week | news outlet | 13 | $11,595,017 |
| 2 | EdSource | news outlet | 13 | $6,797,354 |
| 3 | EdSurge | news outlet | 7 | $6,022,358 |
| 4 | The 74 | news outlet | 8 | $4,645,621 |
| 5 | Education Writers Association | journalism organization | 10 | $4,014,196 |
| 6 | The Texas Tribune | news outlet | 5 | $2,411,236 |
| 7 | Washington Monthly | news outlet | 6 | $2,326,564 |
| 8 | Roadtrip Nation | other media producer | 3 | $2,245,000 |
| 9 | Solutions Journalism Network | journalism organization | 2 | $2,243,145 |
| 10 | National Newspaper Publishers Association | journalism organization | 2 | $1,550,000 |
| 11 | Urban One (Radio One) | other media producer | 1 | $1,499,998 |
| 12 | The Atlantic | news outlet | 4 | $1,460,847 |

## What it does not show

- All that was committed to these organizations. For 26 of them the list has more under other divisions.
- Where the work was done, or which office made a grant. The list files old grants under today's divisions.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

All of it, and what cuts against the figure: [LIMITS.md](LIMITS.md).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [claims.tsv](claims.tsv): sentences for use with the figure and what each rests on
- [sources.tsv](sources.tsv): each source with its address and SHA-256
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the same question for "Global Policy and Advocacy"](../../posted/GR2-filed-under-global-policy-and-advocacy/)

## Check it

From the top folder of the repository:

```sh
python3 -I -B figures/GR5-us-program-roster/check_entry.py --out out/gr5-check
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
