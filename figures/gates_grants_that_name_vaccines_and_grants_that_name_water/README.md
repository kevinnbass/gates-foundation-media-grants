# Of every $100 the Gates Foundation has committed, $18 is in grants that name vaccines and about 50 cents is in grants that name water

![One hundred small squares for $100. Eighteen are in color for the grants that name vaccines, and half a square for the grants that name water](CARD.png)

The Gates Foundation prints one sentence of purpose for each of its grants. This page looks for two words in those sentences.

| The purpose names | Grants | Committed | Of every $100 |
| --- | ---: | ---: | ---: |
| vaccines | 2,629 | $19,257.6 million | $18.21 |
| water | 280 | $555.1 million | $0.52 |

**The foundation also has a topic called "Water, Sanitation and Hygiene". It holds 707 grants with $1,722.9 million, $1.63 of every $100.** In 566 of them the purpose does not name water. Those grants have $1,346.1 million, much of it for toilets and sewage.

- **The tables:** [every grant that names vaccines](tables/grants_that_name_vaccines.tsv), [every grant that names water](tables/grants_that_name_water.tsv), [the whole water, sanitation and hygiene topic](tables/water_sanitation_and_hygiene_topic.tsv), [left out](tables/left_out.tsv), [every way to count](tables/ways_to_count.tsv).
- **The source:** the foundation's own [download of its committed grants](https://www.gatesfoundation.org/about/committed-grants/download), 42,796 grants with $105.7 billion, 1994 to December 1, 2026. Its hash is in [sources.tsv](sources.tsv).
- **What it does not show:** what was paid out, or what each dollar was used for. See [LIMITS.md](LIMITS.md).

## Other ways to count

| Word | What is counted | Grants | Committed | Of every $100 |
| --- | --- | ---: | ---: | ---: |
| vaccines | "vaccin" in any form, the count of this page | 2,629 | $19,257.6 million | $18.21 |
| vaccines | only "vaccine" and "vaccines" | 2,370 | $18,312.5 million | $17.32 |
| vaccines | without "vaccine-preventable", "vaccine-derived" and the like | 2,555 | $18,397.4 million | $17.40 |
| vaccines | with "immunization" as well | 3,009 | $20,916.0 million | $19.78 |
| water | "water" in any form that means water, wastewater too, the count of this page | 280 | $555.1 million | $0.52 |
| water | only the word "water" | 215 | $476.0 million | $0.45 |
| water | every word with "water" in it, waterfront parks too | 296 | $583.8 million | $0.55 |
| water | the topic "Water, Sanitation and Hygiene" | 707 | $1,722.9 million | $1.63 |
| water | the topic or the word | 846 | $1,901.2 million | $1.80 |

## The largest

Grants that name vaccines:

| Year | To | Committed | Purpose, in the foundation's words |
| --- | --- | ---: | --- |
| 2021 | GAVI Alliance | $1,600.0 million | to save lives and protect people's health by increasing equitable and sustainable use of vaccines |
| 2016 | GAVI Alliance | $1,543.8 million | to save children's lives and protect people's health by increasing equitable use of vaccines in lower income countries |
| 2026 | GAVI Alliance | $1,500.0 million | To save lives and protect people's health by increasing equitable and sustainable use of vaccines |
| 2023 | Gates Medical Research Institute | $844.0 million | to develop transformative therapies, biologics, vaccines, and biomarkers that will improve the lives of the world’s poorest populations |
| 1999 | The GAVI Campaign | $750.0 million | to support the immunization of children in 74 countries through the purchase of new vaccines |

Grants that name water:

| Year | To | Committed | Purpose, in the foundation's words |
| --- | --- | ---: | --- |
| 2009 | University of California, Berkeley | $31.1 million | to determine the effectiveness of individual or combined water, sanitation and hygiene on realizing health, social and/or economic impacts, and to ... |
| 2006 | International Bank for Reconstruction and Development | $25.0 million | to support the Water and Sanitation Program to improve and protect the health of poor rural and urban families living in developing countries by ... |
| 2006 | PATH | $24.6 million | to develop, model, evaluate, and introduce strategies for sustainably fulfilling global needs for safe water through household water treatment ... |
| 2008 | IRC International Water and Sanitation Centre | $24.1 million | to develop replicable, country-specific models for sustainable rural water, sanitation and hygiene services while catalyzing the changes in sector ... |
| 2016 | International Bank for Reconstruction and Development | $21.0 million | to contribute to the Global Water Security and Sanitation Partnership as a platform for innovation and scale, testing innovative ideas, building ... |

## Left out

16 grants have a word with "water" in it and are not about water. Most are parks on Seattle's waterfront and toilets that work without water. They have $28.7 million together and stand in [their own table](tables/left_out.tsv).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts everything on this page again from the tables. The last line is `count: PASS`. To make the tables again from the foundation's download, and to see that false rows are caught:

```sh
python3 -IB build/from_list.py LIST.csv FOLDER
python3 -IB build/from_list.py LIST.csv --plant
```

Both need nothing but Python.

## Who read it

The words were counted by a program. Claude, an AI model, read the part around the word in every sentence that has "water" in it, and in the 75 largest grants that name vaccines, which hold 63% of that money. The other sentences on vaccines were counted by the program alone.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Both shares come from `tables/ways_to_count.tsv`: 18 whole squares for $18.21 and half a square for $0.52 of every $100.
