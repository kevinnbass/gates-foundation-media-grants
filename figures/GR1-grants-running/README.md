# In 2025, 73 media organizations had a Gates Foundation grant running, the most of any year. 51 have one listed to run into 2027 or later

![On top the number of media organizations with a grant running in each year from 1997 to 2029, highest in 2025 with 73. Under it 36 organizations with a grant running in ten or more calendar years, each grant a bar from its first to its last listed month, red where it runs into 2027 or later](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) gives each grant a date and a duration. The figure draws all 524 grants to 184 media organizations by both, from the month of the date for as long as the list says.

## What the record shows

Media organizations with a grant running in the year, counted from the month of its date for its listed duration. The figure has the years from 1997 on, here they are from 2010:

| Year | Organizations |
| --- | ---: |
| 2010 | 33 |
| 2011 | 38 |
| 2012 | 38 |
| 2013 | 37 |
| 2014 | 44 |
| 2015 | 52 |
| 2016 | 56 |
| 2017 | 60 |
| 2018 | 58 |
| 2019 | 55 |
| 2020 | 57 |
| 2021 | 59 |
| 2022 | 61 |
| 2023 | 65 |
| 2024 | 68 |
| 2025 | 73 |
| 2026 | 66 |
| 2027 | 51 |
| 2028 | 16 |
| 2029 | 3 |

## What it does not show

- That money moved in a year. A running grant is the term of a commitment and no proof of a payment in it.
- That all 73 had a grant at the same moment. A grant counts for a year if one month of it falls in that year.
- The end for the last years. For 2026 and later it is what the list had by December 1, 2026.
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
- See also [when each of them first appears on the list](../GR6-who-joined-when/)

## Check it

From the top folder of the repository:

```sh
python3 -I -B figures/GR1-grants-running/reproduce_figure.py --out out/gr1 --self-test
python3 -I -B figures/GR1-grants-running/build/check_claims.py
```

The last lines are `REPRODUCED` and `claims: PASS` with their number. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
