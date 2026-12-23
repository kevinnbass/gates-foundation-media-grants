# $345,271,913 of the $574,119,441 that the Gates Foundation committed to media organizations is in grants dated 2016 or later

![One bar for each year from 1997 to 2026, in three shades for news outlets, journalism organizations and other media producers. The highest is 2016 with $47,253,780](figure.png)

The figure adds up all 524 grants to media organizations on the foundation's own [list of committed grants](https://www.gatesfoundation.org/about/committed-grants) by the year of their date.

Kevin Bass posted this picture on X on [December 7, 2026](https://x.com/kevinnbass/status/2130003589401608280).

## What the record shows

Each grant is counted whole in the year of its date. 2026 runs to December 1, the date of the list.

| Year | Committed | Grants |
| --- | ---: | ---: |
| 1997 | $600,000 | 1 |
| 1998 | $275,000 | 2 |
| 1999 | $13,110,021 | 5 |
| 2000 | $628,000 | 3 |
| 2001 | $2,082,470 | 6 |
| 2002 | $2,491,500 | 5 |
| 2003 | $6,569,874 | 5 |
| 2004 | $2,111,761 | 8 |
| 2005 | $3,178,757 | 9 |
| 2006 | $9,698,591 | 9 |
| 2007 | $10,464,696 | 9 |
| 2008 | $11,779,856 | 12 |
| 2009 | $9,577,834 | 11 |
| 2010 | $46,863,886 | 19 |
| 2011 | $14,573,145 | 13 |
| 2012 | $29,024,841 | 21 |
| 2013 | $29,133,728 | 16 |
| 2014 | $18,688,017 | 18 |
| 2015 | $17,995,551 | 30 |
| 2016 | $47,253,780 | 45 |
| 2017 | $20,594,312 | 24 |
| 2018 | $21,645,933 | 23 |
| 2019 | $33,846,367 | 25 |
| 2020 | $34,519,527 | 25 |
| 2021 | $24,719,438 | 24 |
| 2022 | $42,187,442 | 34 |
| 2023 | $41,725,033 | 31 |
| 2024 | $20,651,061 | 27 |
| 2025 | $35,252,061 | 34 |
| 2026 | $22,876,959 | 30 |

## What it does not show

- When the money moved. A grant for five years stands whole in its first year.
- A trend by itself. Most of 2010 is one grant of $27,637,483 to BBC Media Action, the BBC's international development charity, a separate body from the broadcaster.
- Prices. The dollars are those of each year.
- What anybody published, or who decided it. A grant record has the money and its stated purpose, nothing else.
- The foundation's own idea of who the media are. Which grantees count as media organizations, and in which class, is the author's classification ([every name with its class](../../data/committed/grantee_classification.tsv)).

## The tables and the source

- [facts.tsv](facts.tsv): every number on the figure and how it is counted
- [rows.tsv](rows.tsv): the rows it is counted from
- [record.tsv](record.tsv): every string on the figure
- The whole list as saved on December 6, 2026: [grants_committed.tsv](../../data/committed/grants_committed.tsv), [its address and SHA-256](../../data/committed/SOURCE.tsv)
- See also [the grants since January 2025](../GS5-committed-since-january-2025/)

## Check it

From the top folder of the repository:

```sh
python3 -I reproduce_posted.py --verify-files --figure GO3
python3 -I reproduce_posted.py --figure GO3
```

The last line is `REPRODUCED`. How to draw the picture again: [REPRODUCE.md](REPRODUCE.md).
