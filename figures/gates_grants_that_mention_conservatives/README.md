# Four of the Gates Foundation's 42,864 grants mention conservatives, and all four are for lobbying firms

![Two numbers, 42,864 grants of the Gates Foundation and 4 that mention conservatives, over the four grants with firm, city and sum, and a cut from the foundation's page with the words "among conservative policymakers" marked](CARD.png)

The Gates Foundation prints one sentence of purpose for each of its grants. The word "conservative" or "Conservatives" stands in four of them, $2.8 million together.

| Committed | To | On the list | Purpose, in the foundation's words |
| --- | --- | ---: | --- |
| [September 2022](https://www.gatesfoundation.org/about/committed-grants/2022/09/inv-050718) | Wellington Advocacy Inc., Calgary | $257,500 | "to engage Canadian Conservatives on foreign assistance and international development" |
| [September 2023](https://www.gatesfoundation.org/about/committed-grants/2023/09/inv-059684) | Kyle House Group, Washington | $750,000 | "to build support for foreign assistance and global health issues among conservative policymakers" |
| [June 2024](https://www.gatesfoundation.org/about/committed-grants/2024/06/inv-071811) | Wellington Advocacy Inc., Calgary | $600,966 | "To engage Canadian Conservatives on foreign assistance and international development" |
| [March 2025](https://www.gatesfoundation.org/about/committed-grants/2025/03/inv-080836) | Kyle House Group, Washington | $1,186,000 | "To build support for foreign assistance and global health issues among conservative policymakers through education." |

**Both firms lobby.** Kyle House Group files lobbying reports in Washington for eleven clients this year. Wellington Advocacy offers "Lobbying" by that word [on its own site](https://wellingtonadvocacy.com/services/ngo-partnership-development/), and it was registered in Washington for one client in 2023 and 2024.

**The foundation also funds think tanks on both sides.** The American Enterprise Institute, a conservative think tank, has 22 grants with $10.6 million, and the Center for American Progress has 24 with $19.3 million. One of those, of April 2014, was for "developing and disseminating progressive policy ideas". So this page is about a word, and not about every grant to a conservative group.

**The firm in Washington is on two lists.** Kyle House Group has six grants of the Gates Foundation in all, $7,858,612 since June 2015. It also has four contracts on the list of Coefficient Giving, the charity that was called Open Philanthropy, $3,902,500 since January 2023, all with the title "Aid Policy Strategy". [All ten](tables/kyle_house_group_on_two_lists.tsv).

- **The tables:** [the four grants](tables/the_four_grants.tsv), [political words on the whole list](tables/political_words.tsv), [the firm's clients in 2026](tables/clients_2026.tsv), [the two think tanks](tables/two_think_tanks.tsv), [the firm on two lists](tables/kyle_house_group_on_two_lists.tsv), [the words quoted here](tables/words.tsv).
- **The source:** the foundation's own [download of its committed grants](https://www.gatesfoundation.org/about/committed-grants/download), 42,864 grants, 1994 to December 15, 2026, and the federal lobbying register. See [sources.tsv](sources.tsv).
- **What it does not show:** that a grant paid for lobbying. See [LIMITS.md](LIMITS.md).

## The clients of the firm in Washington

In the third quarter of 2026 Kyle House Group reported lobbying on the foreign aid bills, "House and Senate FY27 State Foreign Operations Bills", for nine of its eleven clients. **Seven of the nine are on the Gates Foundation's list themselves.**

| Client, as filed | Reported income, January to September 2026 | Foreign aid bills | Gates grants | Committed by Gates | Last grant |
| --- | ---: | --- | ---: | ---: | --- |
| [MALNUTRITION ADVOCACY FUND](https://lda.gov/filings/public/filing/9225da59-a444-4d56-b416-2972abe3b567/print/) | $480,000 | yes | none |  |  |
| [OPEN PHILANTHROPY ACTION FUND](https://lda.gov/filings/public/filing/5fd56d9f-5730-4417-9f4a-b8b48e5fa42a/print/) | $350,000 | yes | none |  |  |
| [BETTER WORLD FUND](https://lda.gov/filings/public/filing/ece66b5c-ed1b-492f-861d-9af105df2e2f/print/) | $180,000 | yes | 1 | $25,000 | 2010-09 |
| [THE GAVI ALLIANCE](https://lda.gov/filings/public/filing/52a073e3-8117-4450-9d6f-8294fb366884/print/) | $150,000 | yes | 12 | $6,455.1 million | 2026-06 |
| [INSTITUTE OF INTERNATIONAL EDUCATION](https://lda.gov/filings/public/filing/1d8056d8-ab9b-4209-9ea6-96dc3a83e058/print/) | $120,000 | yes | 2 | $5.5 million | 2020-11 |
| [ONE ACRE FUND](https://lda.gov/filings/public/filing/7e5cde4c-fb09-4f64-bfa4-137b035dfdc6/print/) | $110,000 | yes | 4 | $20.1 million | 2026-11 |
| [CEPI-U.S.](https://lda.gov/filings/public/filing/b67f5f7c-1033-4007-8fe7-26a4180202ec/print/) | $90,000 | yes | 6 | $271.8 million | 2022-08 |
| [WINROCK INTERNATIONAL](https://lda.gov/filings/public/filing/9219b74f-0240-4d91-a7f7-d7e1d825ec10/print/) | $70,000 | no | 1 | $250,785 | 2007-08 |
| [CUMMINS INC.](https://lda.gov/filings/public/filing/44fe98c9-bf65-4e93-bfbb-3b6ea23b8e1a/print/) | $60,000 | no | none |  |  |
| [US PHARMACOPEIA](https://lda.gov/filings/public/filing/5c1609cc-3a9e-4e1f-9bdd-8e4629637a19/print/) | $60,000 | yes | 2 | $2.3 million | 2025-12 |
| [PATH](https://lda.gov/filings/public/filing/160ecaff-77d7-463b-a57e-2a958331d0ef/print/) | $30,000 | yes | 467 | $3,314.4 million | 2026-12 |

## Other political words

| Word in the purpose | Grants |
| --- | ---: |
| conservative, conservatives | 4 |
| Republican, Republicans | none |
| Democrat, Democrats | none |
| center-right, right-wing, left-wing | none |
| progressive, progressives | 8 |
| liberal, liberals | 2 |
| bipartisan | 8 |

"Progressive" is political in three of the eight, and "liberal" stands only in "liberal arts".

## Check it

```sh
python3 -IB build/count.py --check
```

It counts everything on this page again from the tables. The last line is `count: PASS`. To count the words and names again in the foundation's download:

```sh
python3 -IB build/from_list.py LIST.csv
python3 -IB build/from_list.py LIST.csv --plant
```

Both need nothing but Python.

## Who read it

The words were counted by a program. The four grants, the eleven lobbying reports of the third quarter and all ten purposes with "progressive" or "liberal" were read by Claude, an AI model.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from the foundation's page of its grant of September 2023, https://www.gatesfoundation.org/about/committed-grants/2023/09/inv-059684 . It shows three whole lines, as an ordinary browser 421 points wide showed the page on December 22, 2026, nothing set anew. The color under the words is ours. The hash of the page and the place of the cut are in `page/CUT.json`. The rows come from `tables/the_four_grants.tsv`.
