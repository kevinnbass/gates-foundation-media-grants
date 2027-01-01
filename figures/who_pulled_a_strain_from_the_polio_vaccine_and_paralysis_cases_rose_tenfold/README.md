# WHO and its partners pulled a strain from the polio vaccine, and paralysis cases rose tenfold

**In April 2016 the World Health Organization and its partners in the polio program had 155 countries and territories take one strain, type 2, out of the oral polio vaccine within two weeks. A backup shot was "deemed a prerequisite", and the program had "only half" of the doses it needed. From the switch to May 15, 2024, mutated forms of that strain paralyzed 3,393 people in 43 countries, against about 300 in the six years before. A report ordered by the program itself says: "The findings are clear: the switch was a failure."**

![Polio cases from mutated forms of the vaccine's type 2 strain by year: 9 to 73 a year before April 2016, 13 to 1,001 a year after](CARD.png)

| Year, May to April | Cases | Countries |
|---|---|---|
| 2010-11 | 56 | 7 |
| 2011-12 | 71 | 6 |
| 2012-13 | 58 | 6 |
| 2013-14 | 73 | 5 |
| 2014-15 | 39 | 5 |
| 2015-16 | 9 | 3 |
| **April 2016: the strain is pulled** | | |
| 2016-17 | 13 | 4 |
| 2017-18 | 91 | 3 |
| 2018-19 | 84 | 7 |
| 2019-20 | 544 | 21 |
| 2020-21 | 1,001 | 24 |
| 2021-22 | 758 | 20 |
| 2022-23 | 601 | 20 |
| 2023-24 | 301 | 20 |

The years after the switch add up to 3,393. So does the report's separate table of countries.

## How it paralyzes
The drops hold a live, weakened virus. Where too few children are protected, it can pass from child to child, mutate and paralyze. The vaccine protects; the outbreaks grow where children haven't had enough of it. After the switch the program fought the outbreaks with drops that held the same strain, and some of those campaigns started new outbreaks. The report says of the countries that had stopped an outbreak that more than 60 percent reported another one later, "including due to seeding from their OPV2 outbreak response".

## What the board knew
![Three passages of the board's minutes, September 25, 2015 and April 12, 2016](CARD_2.png)

Five bodies sat on the program's board: WHO, UNICEF, Rotary, the American CDC, whose head was in the chair on both days, and the Gates Foundation.

| Day | What the papers say |
|---|---|
| Sept. 25, 2015 | The Gates Foundation's board member notes that more shots before the switch are "unlikely, but other alternatives should be considered" |
| Sept. 25, 2015 | The chair sums up: the switch in April 2016 "despite delays in IPV introduction as recommended by the SAGE working group" |
| April 8, 2016 | WHO: in the countries that have to wait, immunity is high and the risk "is minimal" |
| April 12, 2016 | The board suspends the shots for "approximately 45" countries until late 2017, to build a reserve |
| April 17, 2016 | The switch begins |

## Two verdicts
Roland Sutter was responsible at WHO for developing the policy of the switch.
- **August 30, 2018:** the switch "was a success, but challenges remain".
- **September 30, 2024**, with Natalia Molodecky: "The findings are clear: the switch was a failure."

## The tables
- `tables/1_cases_by_year.tsv`: the chart.
- `tables/2_cases_by_country.tsv`: 53 countries, before and after, and when each got the shot.
- `tables/3_other_numbers.tsv`: doses, averages, the two biggest givers, the days in April 2016.
- `tables/4_what_the_papers_say.tsv`: every passage used, word for word, with its page and address.

`sources.tsv` has the address of each paper, the day it was opened and its checksum.

## How to check
`python3 build/count.py --check` makes the tables again from `sources/`, adds up the cases two ways and stops on any changed number. `python3 build/count.py` writes the tables. `python3 build/draw.py` draws the cards (needs Pillow). The yearly numbers are in Figures 2 and 5 of the report (printed pages 8 and 11), the countries in its Annex B (pages 49, 50, 55 and 56).

What speaks against a big reading: `LIMITS.md`.
