# Of the Gates Foundation's grants to serve Africa, 65.8% of the dollars are committed to grantees in the United States or Europe and 28.1% to grantees in Africa

![65.8% as the large number. Three bars on one scale: grantees in the United States 46.2%, in Europe 19.6%, in Africa 28.1%, of $26.08 billion for Africa](figure.png)

9,042 of the 42,796 grants on the foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) name Africa as a region they serve. Many name other regions, too, so each commitment was divided equally among the regions it names. That gives $26.08 billion for Africa. The division is the author's estimate, the list has no shares.

## What the record shows

Where the grantees of the grants for Africa are, by the country on the grant:

| Grantee in | Grants | Committed | Share |
| --- | ---: | ---: | ---: |
| United States | 3,892 | $12,055,556,181 | 46.2% |
| Europe | 1,648 | $5,112,975,984 | 19.6% |
| Africa | 2,903 | $7,329,637,339 | 28.1% |
| Other countries | 595 | $1,570,109,141 | 6.0% |
| No country on the grant | 4 | $13,635,892 | 0.1% |

The same with other rules:

|  | Grants | Counted | United States or Europe | Africa |
| --- | ---: | ---: | ---: | ---: |
| Every grant that names Africa, divided by region | 9,042 | $26.08 billion | 65.8% | 28.1% |
| Only the grants that name Africa alone | 6,199 | $19.40 billion | 58.4% | 36.5% |
| The foundation's whole list | 42,796 | $105.74 billion | 83.2% | 7.6% |

## What it does not show

- Where the money was spent, or who gained by it. The country is the one the list prints for the grantee. A group in Seattle can run a clinic in Nigeria.
- That the United States and Europe have more of these grants than of the others. On the whole list they have 83.2%.
- The same share for the number of grants. By number 2,903 of the 9,042 have a grantee in Africa.
- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.

All of it, and what cuts against the figure: [LIMITS.md](LIMITS.md).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- [claims.tsv](claims.tsv): sentences for use with the figure and what each rests on
- [sources.tsv](sources.tsv): each source with its address and SHA-256
- [by_country.tsv](by_country.tsv): the same by country
- [by_recipient.tsv](by_recipient.tsv): the same by grantee
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the same question for the media grants alone](../../posted/GR4-region-served-four-regions/)

## Check it

In this folder:

```sh
python3 -IB check_tables.py
python3 -IB check_entry.py --out "$(mktemp -d)/check"
```

The last line of each begins with `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
