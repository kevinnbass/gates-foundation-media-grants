# In 2021, 51 Gates Foundation grants had the word "Black" in their purpose and 3 had AI. In 2026 it is 0 and 251

![Two lines that cross, 2019 to 2026, on one scale, grants a year whose stated purpose has the word. "Black" goes from 34 in 2019 over 51 in 2021 to 0 in 2026, "AI" from 7 over 3 to 251](CARD.png)

The Gates Foundation prints one sentence of purpose for each of its grants. This page counts two words in those sentences, year by year, on the foundation's own list as updated on December 15, 2026. The last grant with the word "Black" is of January 2025. The 4,979 grants since then do without it.

| Year | All grants | "Black" | Different sentences | "AI" | Different sentences |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | 1,853 | 34 | 23 | 7 | 7 |
| 2020 | 2,125 | 58 | 29 | 2 | 2 |
| 2021 | 2,044 | 51 | 36 | 3 | 3 |
| 2022 | 1,958 | 28 | 24 | 10 | 9 |
| 2023 | 2,395 | 45 | 17 | 107 | 36 |
| 2024 | 2,568 | 18 | 15 | 89 | 87 |
| 2025 | 2,499 | 1 | 1 | 158 | 153 |
| 2026 | 2,533 | 0 | 0 | 251 | 232 |

From 2020 to 2023 the word "Black" stands in 182 grants, $237.5 million together. In 2026 one grant in ten names AI, 251 of 2,533.

- **The tables:** [by year](tables/by_year.tsv), [every grant that says "Black"](tables/grants_that_say_black.tsv), [every grant that says AI](tables/grants_that_say_ai.tsv), [left out, with the reason](tables/left_out.tsv), [other words about race](tables/words_about_race.tsv), [groups with such a name since February 2025](tables/groups_since_february_2025.tsv), [every quotation with its place](tables/words.tsv).
- **The source:** the foundation's own [download of its committed grants](https://www.gatesfoundation.org/about/committed-grants/download). Addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** that the foundation stopped giving to Black groups, or why the word went. See [LIMITS.md](LIMITS.md).

## The word went, the money did not all go

These groups got grants since February 2025. In none of the purposes does the word "Black" stand.

| Month | Group | Committed | Purpose, in the foundation's words |
| --- | --- | ---: | --- |
| August 2025 | The Howard University | $20,000 | To support institutional transformation efforts and advance postsecondary outcomes of equitable value. |
| November 2025 | African American Mayors Association Inc. | $488,501 | to provide general operating support. |
| November 2025 | Black Freedom Fund | $100,000 | to provide general operating support. |
| April 2026 | United Negro College Fund, Inc. | $449,995 | to support learning and design of shared data services models that strengthen educational infrastructure at higher education institutions and improve student support and outcomes |
| May 2026 | United Negro College Fund, Inc. | $486,540 | to improve student learning in mathematics by supporting the development and use of effective instructional resources and strengthening teaching practices in higher education. |
| May 2026 | Black Freedom Fund | $531,767 | To support pathways field-building efforts in California, highlighting early learnings from California proof points. |
| August 2026 | The Morehouse School of Medicine Inc. | $400,000 | To support research identifying how inflammatory signals carried from the maternal gut to the placenta impair fetal growth, and testing whether restoring the placenta's antioxidant defenses can reverse that damage. |
| October 2026 | Black Mamas Matter Alliance, Inc. | $300,000 | To support a public education campaign connecting audiences in the United States to progress in maternal health globally, drawing on maternal health practitioners and advocates in the United States, Ghana, the United Kingdom and Canada. |
| November 2026 | Black Freedom Fund | $875,000 | To support pathways field-building efforts in California and nationally, highlighting early learnings from California proof points and other pathways efforts. |

## The last one

[January 2025](https://www.gatesfoundation.org/about/committed-grants/2025/01/inv-061626), Johns Hopkins University, $12,000,000:

> to scale the use of high quality on-track systems and resources to help school districts support more Black, Latino, and low- income students remain on-track to graduate

## Other words about race

The same list, searched the same way:

| Word | Grants in 2021 | Grants since February 2025 |
| --- | ---: | ---: |
| Black | 51 | 0 |
| African American | 2 | 0 |
| of color | 9 | 0 |
| race, racial, racism | 15 | 0 |
| HBCU | 2 | 1 |
| Latino, Latinx, Hispanic | 41 | 2 |

HBCU stands for Historically Black Colleges and Universities.

## What the foundation's website says

The foundation's page on [diversity, equity, and inclusion](https://www.gatesfoundation.org/about/diversity-equity-inclusion), read on December 22, 2026:

> We are working toward a future that is more diverse, equitable, and inclusive for all. When the ability to enjoy good health, secure greater educational outcomes, and move and stay out of poverty is unimpeded by race, gender, or other human differences, we will be living in that future.

## In those months

These are dates and no causes. The list gives no reason for the wording of a grant, and the word was fading before them, from 45 grants in 2023 to 18 in 2024.

- **January 21, 2025.** [Executive Order 14173](https://www.federalregister.gov/documents/2025/01/31/2025-02097/ending-illegal-discrimination-and-restoring-merit-based-opportunity) says that "each agency shall identify up to nine potential civil compliance investigations of publicly traded corporations, large non-profit corporations or associations, foundations with assets of 500 million dollars or more".
- **April 2025.** The foundation's [statement on its scholarship](https://www.gatesfoundation.org/about/newsroom/press-releases/2025/04/scholarship-program): "In September 2024, we began evaluating our Gates Scholarship program to ensure the program was reaching the broadest range of low-income students. It has been decided to expand eligibility to all Pell Grant-eligible students in order to achieve this goal." The Chronicle of Philanthropy wrote that the foundation "has decided to open its signature scholarship program to students of all races", less than two weeks after a [complaint to the tax authority](https://www.philanthropy.com/news/gates-foundation-alters-scholarship-programs-meant-for-black-brown-and-indigenous-students/). Until then a student had to be "African American, American Indian or Alaska Native, Asian and Pacific Islander American, or Hispanic American" ([Journal of Blacks in Higher Education](https://jbhe.com/2025/04/the-gates-foundation-scholarship-eliminates-race-from-eligibility-requirements/)).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the grants and the sentences again from the tables and looks for every quotation of this page. The last line is `count: PASS`. To make the tables again from the foundation's download, and to see that false rows are caught:

```sh
python3 -IB build/from_list.py LIST.csv FOLDER
python3 -IB build/from_list.py LIST.csv --plant
```

Both need nothing but Python.

## Who read it

The words were counted by a program. Claude, an AI model, then read every sentence that has one of the two words, in the part around the word, and found the grants that are left out.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Every point of both lines comes from `tables/by_year.tsv`, on one scale that begins at zero.
