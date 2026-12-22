# The word "girls" is in 268 of the Gates Foundation's grants, the word "boys" in 10

![Two large numbers side by side, 268 for the word girls and 10 for the word boys](CARD.png)

The Gates Foundation prints the purpose of every grant. The word "girls" is in 268 of them, together $809,724,609. The word "boys" is in 10, together $6,828,424. 4 have both words.

Since December 2006 the word "boys" is in 6 grants. Three are about family planning, one about "healthier online narratives around masculinity", one about gender equality, one about "gender-equitable attitudes among boys". All ten are in the table.

| Committed | Sum | Grantee | What it is about | Purpose on the list |
| --- | ---: | --- | --- | --- |
| 2026-05 | $1,290,812 | Surgo Health P.B.C. | family planning | To improve access to family planning services by generating evidence on how engaging men and boys can increase informed uptake in communities with limited access across six geographies. |
| 2025-10 | $329,051 | University of Southern California | masculinity | To identify and promote healthier online narratives around masculinity for adolescent boys and young men to support positive health and economic outcomes. |
| 2019-10 | $1,071,000 | Project Concern International | family planning | to design appropriate approach and solutions to engage men and boys in Self Help Group families to achieve mutual decision and behavior change related to Nutrition and Family Planning |
| 2018-10 | $949,975 | International Center for Research on Women | family planning | To support review of consolidate lessons from various approaches and programs on engaging men/boys in family planning, inform development of innovative approaches and undertake rapid testing of new approaches |
| 2017-11 | $805,417 | Equimundo Center for Masculinities and Social Justice | gender equality | to enhance the global knowledge base on men and boys, SRHR and gender equality, to identify gaps, and to make this knowledge actionable in terms of data collection and research, programming, and policy to shift the paradigm on men, gender e |
| 2016-02 | $1,832,169 | Swaziland Action Group Against Abuse (SWAGAA) | gender attitudes | to introduce testing and new approaches targeting the most vulnerable girls and build gender-equitable attitudes among boys and build capacity with community-based groups and government institutions |
| 2004-03 | $120,000 | Boys & Girls Clubs of King County | a club for boys and girls | to support the IWASIL Native American Boys & Girls Club |
| 2001-10 | $105,000 | Portland House of Umoja | a home against gangs | to support a residential program for middle school age African-American boys to decrease the risk of gang involvement |
| 2000-06 | $200,000 | Boys & Girls Clubs of Whatcom County | a club for boys and girls | to construct a new Boys and Girls Club in the Roosevelt neighborhood |
| 1999-10 | $125,000 | Ruth Dykeman Children's Center | a home for boys and girls | to support a state-of-the-art treatment home for boys and girls aged 6-12 |

- **The tables behind the card:**
  - [the_ten.tsv](tables/the_ten.tsv): the ten grants with the word "boys"
  - [grants.tsv](tables/grants.tsv): every grant with the word girl, girls or boys
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
- **What it does not show:** how many boys or girls the foundation helps. Most grants name neither. See [LIMITS.md](LIMITS.md).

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
