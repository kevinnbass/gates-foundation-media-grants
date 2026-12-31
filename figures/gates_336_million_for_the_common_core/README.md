# The Gates Foundation committed $336 million in 265 grants for the Common Core

![One large number, $336 million, over nine columns with the number of grants a year, 2009 to 2017](CARD.png)

The Gates Foundation's own list has 265 grants whose purpose names the Common Core, the standards for math and English in American schools. Together they come to $336,006,812, from 2008 to 2019.

In May 2016 the foundation's chief executive wrote that it had "underestimated the level of resources and support required for our public education systems to be well-equipped to implement the standards".

| Committed | Sum | Grantee | Purpose on the list |
| --- | ---: | --- | --- |
| 2014-05 | $12,750,300 | New Venture Fund | to support Common Core State Standards implementation |
| 2015-08 | $10,800,000 | New Venture Fund | to support the implementation of the Common Core Standards |
| 2011-06 | $9,800,877 | Kentucky Department of Education | to provide organizational support to the Kentucky Department of Education related to implementation of the Common Core State Standards & teacher development and evaluation systems |
| 2011-06 | $9,707,210 | Colorado Education Initiative | to provide organizational support to the Colorado Legacy Foundation related to implementation of the Common Core State Standards & teacher development and evaluation systems |
| 2011-06 | $9,388,911 | Council of Chief State School Officers | to support the Common Core State Standards work |
| 2012-06 | $9,297,699 | Achieve, Inc. | to strengthen and expand the ADP Network, provide more support to states for CCSS implementation, and build strategic national and statewide alliances by engaging directly with key stakeholders |
| 2010-11 | $8,149,935 | New Visions for Public Schools, Inc | to support the Common Core/Career and College initiative (C4) effort designed to improve student achievement and teacher effectiveness through key strategies |
| 2016-08 | $7,900,010 | New Venture Fund | to support national communications work around Common Core, high-quality and aligned assessments, and ESSA implementation |
| 2014-11 | $7,500,000 | Consortium for Educational Change | to support the high-quality integration of Common Core State Standards and new teacher feedback and evaluation systems |
| 2016-09 | $6,578,000 | CORE Districts | to use Local Education Agencies Implementation Networks to support instructional improvement aligned with Common Core State Standards |
| 2011-06 | $6,526,252 | Louisiana Department of Education | to provide organizational support to the Louisiana Department of Education related to implementation of the Common Core State Standards & teacher development and evaluation systems |
| 2009-11 | $5,549,352 | James B. Hunt, Jr. Institute for Educational Leadership and Policy Foundation, Inc. | to provide state-level policy and communications support to states seeking to rapidly implement the Common Core |

## The dollars by year, and the letter of May 2016

![Dollars promised for the Common Core by year, 2008 to 2019, in orange the years before the letter of May 23, 2016](PICTURE_DOLLARS_BY_YEAR.png)

$305,656,018 of the $336,006,812 was committed by the end of 2015, before the chief executive's letter of May 23, 2016, which says that the foundation "missed an early opportunity to sufficiently engage educators - particularly teachers - but also parents and communities". The table: [dollars_by_year.tsv](tables/dollars_by_year.tsv). It is a sum of [grants.tsv](tables/grants.tsv) by year.

![The foundation's own page of a grant of $2,000,000, with the words "reduce opposition to the Common Core" marked](PICTURE_GRANT_PAGE.png)

The foundation's page of grant OPP1154045, July 2016, $2,000,000. To "reduce opposition to the Common Core" is one of several goals in its purpose; the page gives no split. No paper says that the letter and this grant have to do with each other.

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): every one of the grants, the table above shows the twelve largest
  - [words.tsv](tables/words.tsv): the foundation's own words on it
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Education Week, "Gates Chief Acknowledges Common-Core Missteps", May 2016, with the words of the letter: https://www.edweek.org/teaching-learning/gates-chief-acknowledges-common-core-missteps/2016/05
- **What it does not show:** whether the standards helped children, or who wrote them. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
