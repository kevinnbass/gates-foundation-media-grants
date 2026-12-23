# The Gates Foundation committed $4,300,000 to The Guardian in August 2023 "to continue operating The Guardian Global Development vertical and to continue its positive influence on priority audiences on key foundation strategic topics"

![The purpose of the grant to The Guardian in large type, whole. Under it 19 well-known Western news outlets, each with its sum, its grants and its years: NPR first with $26,085,165](figure.png)

The sentence is the purpose of one grant, word for word as the foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) prints it. The list has the grant under theguardian.org. The word "its" stands for the paper's Global Development section. Under the sentence the card has 19 news outlets that readers know, with $119,953,806 in 73 grants, dated 1998 to 2026. They were picked for this figure, it is not a ranking.

## What the record shows

The rows of the card, largest first:

| News outlet | Country | Committed | Grants | Years |
| --- | --- | ---: | ---: | --- |
| NPR | US | $26,085,165 | 12 | 2000 to 2023 |
| The Guardian | UK | $17,354,391 | 8 | 2011 to 2023 |
| The Telegraph | UK | $8,283,179 | 3 | 2017 to 2025 |
| Le Monde | France | $7,338,232 | 7 | 2014 to 2025 |
| GBH (WGBH) | US | $6,999,999 | 2 | 2003 to 2009 |
| Semafor | US | $6,075,000 | 2 | 2025 to 2026 |
| Univision | US | $5,924,043 | 3 | 2012 to 2016 |
| El País | Spain | $5,855,466 | 4 | 2013 to 2025 |
| Der Spiegel | Germany | $5,437,294 | 2 | 2018 to 2021 |
| WETA (producer of PBS NewsHour) | US | $4,779,400 | 5 | 1998 to 2023 |
| CNN | US | $4,600,000 | 1 | 2020 |
| NBCUniversal (NBC News) | US | $4,373,500 | 3 | 2010 to 2013 |
| BBC | UK | $3,668,657 | 3 | 2015 to 2020 |
| Foreign Policy (The Slate Group) | US | $3,376,888 | 5 | 2021 to 2026 |
| Financial Times | UK | $2,360,345 | 4 | 2015 to 2022 |
| The Associated Press | US | $2,152,723 | 1 | 2023 |
| The Economist Group | UK | $1,900,000 | 2 | 2022 to 2026 |
| The Atlantic | US | $1,710,958 | 4 | 2015 to 2021 |
| The Independent | UK | $1,678,566 | 2 | 2024 to 2026 |

## What it does not show

- What was paid. A commitment is a promise that can be paid over years, and the list doesn't show the payments.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- A usual purpose. The line was picked for its words. All 73 purposes of these grants are in [quotes.tsv](quotes.tsv), and it is the only one with the word "foundation".
- All news outlets. 27 others with $1,500,000 or more are listed in [LIMITS.md](LIMITS.md).
- BBC Media Action in the BBC's row. It is the BBC's international development charity, a separate body from the broadcaster, with a line of its own on the list.

All of it, and what cuts against the figure: [LIMITS.md](LIMITS.md).

## The tables and the source

- [record.tsv](record.tsv): every number on the figure and how it is counted
- [quotes.tsv](quotes.tsv): the purposes word for word
- [claims.tsv](claims.tsv): sentences for use with the figure and what each rests on
- [sources.tsv](sources.tsv): each source with its address and SHA-256
- [record/grants_of_the_19.tsv](record/grants_of_the_19.tsv): the grants, one a row
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the same rows with three purposes](../GN1-well-known-western-news-names/)
- See also [every purpose of the grants to CNN, NPR and Semafor](../what_the_grants_to_cnn_npr_and_semafor_are_for/)

## Check it

In this folder:

```sh
python3 -I -B build/check.py
```

The last line begins with `ENTRY CHECK: PASS`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md). What was checked before it was published: [CHECKS.md](CHECKS.md).
