# 40 of the 13,730 names on the Gates Foundation's list of committed grants have 43.0% of its $105.7 billion

![The 40 largest names on the list as bars, largest first: GAVI Alliance $6,455,053,084, The Global Fund $4,871,233,624, World Health Organization $4,637,576,406. Red marks the 11 names with $1 billion or more](figure.png)

The foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants), updated December 1, 2026, has 42,796 grants dated March 1994 to December 2026. The 40 largest names have $45,428,597,186 in 4,567 grants. 8,909 names have a single grant. The median grant is $400,000.

## What the record shows

The 11 names with $1 billion or more:

|  | Name as the list prints it | Committed | Grants | Years |
| ---: | --- | ---: | ---: | --- |
| 1 | GAVI Alliance | $6,455,053,084 | 12 | 2009 to 2026 |
| 2 | The Global Fund to Fight AIDS, Tuberculosis and Malaria | $4,871,233,624 | 50 | 2001 to 2026 |
| 3 | World Health Organization | $4,637,576,406 | 580 | 1998 to 2026 |
| 4 | PATH | $3,303,363,724 | 464 | 1995 to 2026 |
| 5 | University of Washington Foundation | $2,164,412,038 | 409 | 1995 to 2026 |
| 6 | United States Fund for UNICEF | $2,142,825,783 | 294 | 1999 to 2026 |
| 7 | The Rotary Foundation of Rotary International | $1,898,746,700 | 10 | 2007 to 2026 |
| 8 | International Bank for Reconstruction and Development | $1,827,856,781 | 257 | 2000 to 2026 |
| 9 | Gates Medical Research Institute | $1,322,971,140 | 3 | 2017 to 2023 |
| 10 | United Negro College Fund, Inc. | $1,318,312,141 | 41 | 1998 to 2026 |
| 11 | The GAVI Campaign | $1,137,924,662 | 6 | 1999 to 2011 |

## The second picture: the single grants

![The single grants on the list by size: 74 grants of $100 million or more come to $26.2 billion, 11,707 grants under $100,000 to $345.2 million](figure_2.png)

| Size of the grant | Grants | Committed |
| --- | ---: | ---: |
| Under $100,000 | 11,707 | $345,205,586 |
| $100,000 to under $1 million | 16,963 | $6,668,707,281 |
| $1 million to under $10 million | 12,454 | $37,439,682,352 |
| $10 million to under $100 million | 1,598 | $35,051,641,154 |
| $100 million or more | 74 | $26,237,262,141 |

## What it does not show

- What was committed to an organization under all its names. A total here is that of one printed name. The World Health Organization's offices stand apart, for example, and so does The GAVI Campaign.
- All of the foundation's giving. It is the sum of this list.
- Where the money was used. The list prints where the grantee is.
- Prices. A dollar of 1999 counts like a dollar of 2026.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.

All of it, and what cuts against the figure: [LIMITS.md](LIMITS.md).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [claims.tsv](claims.tsv): sentences for use with the figure and what each rests on
- [sources.tsv](sources.tsv): each source with its address and SHA-256
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the World Health Organization with all its offices](../gates_6_billion_for_the_world_health_organization/)

## Check it

From the top folder of the repository:

```sh
python3 -I -B figures/gates-whole-list/check_entry.py --out out/whole-list-check
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
