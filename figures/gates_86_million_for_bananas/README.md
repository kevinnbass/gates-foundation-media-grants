# The Gates Foundation committed $86 million to bananas

![One large number, $86 million, over a cut from the Gates Foundation's own page of one grant](CARD.png)

The Gates Foundation's own list has 28 grants whose purpose names bananas or plantains and no other crop, $85,663,908 together, from 2005 to 2026. With those that name other crops too it is $159,512,836 in 40 grants.

One of them, $29,848 in August 2013, is "to host a conference to discuss strategies for banana and plantain improvement".

| Committed | Sum | Grantee | Purpose on the list |
| --- | ---: | --- | --- |
| 2023-04 | $29,968,667 | International Potato Center | to develop modern and efficient breeding systems for important root, tuber, and banana staple crops for Sub-Saharan Africa that provide superior products to seed systems to deliver benefit to small-scale producers. |
| 2014-10 | $13,873,600 | International Institute of Tropical Agriculture | to enhance regional food security and livelihoods significantly and sustainably through an efficient East African highland banana breeding pipeline that produces high yielding and more nutritious cooking banana cultivars acceptable to consu |
| 2019-09 | $12,391,000 | International Institute of Tropical Agriculture | to develop an effective banana breeding system capable of delivering rapid genetic gains in yield, pest and disease resistance, and eating quality for East and Central African farmers |
| 2021-11 | $10,504,248 | National Agricultural Research Organization | to develop novel, efficacious, safe and low CoGs microbial pesticides for smallholder farmers that cultivate maize, sorghum, banana and/or yam. |
| 2017-11 | $8,295,631 | CIRAD (French Agricultural Research Center for International Development) | to develop the tools to allow better definition of product profiles for breeders, and tools that will allow them to breed for quality traits of roots, tubers, and bananas (RTB) |
| 2016-11 | $6,527,791 | AgBiome, Inc. | to identify and validate biological fungicides to control one or more of three major crop diseases important in Sub-Saharan Africa including sorghum anthracnose, black Sigatoka in banana, and aflatoxin contamination in maize |
| 2014-08 | $6,383,203 | Farm Concern International | to optimize profitability and productivity by catalyzing market oriented value chain- wide competitiveness and investments in banana and sweet potato for increased household income |
| 2016-09 | $6,200,000 | National Agricultural Research Laboratories | to create effective decision-support tools for farmers and extension agents in Uganda and Tanzania to improve banana productivity for resource-poor banana farmers and ensure crop resilience against future challenges including climate variab |
| 2015-11 | $6,168,421 | University of Queensland | to develop management strategies to enable continued banana-plantain production in areas of Sub-Saharan Africa severely affected by banana bunchy top disease, restrict further spread of the disease, and to search in Southeast Asia for banan |
| 2023-11 | $5,429,490 | Badan Riset dan Inovasi Nasional (BRIN) (National Research and Innovation Agency) | to initiate seed-based collection of wild bananas for gene banks, characterize some for important traits, and initiate pre-breeding in genetic pools of uniform genome structure to test and validate a more efficient new breeding strategy |
| 2025-10 | $4,900,000 | International Institute of Tropical Agriculture | to support banana networks to improve pre-breeding and validate elite variety candidates to release durable banana varieties with high potential to increase agricultural productivity and income for smallholder farmers in Sub-Saharan Africa |
| 2025-10 | $4,600,000 | CGIAR System Organization | to develop high-performing cassava, yam, banana, sorghum, pearl millet and goundnut seed products for small-scale commercializing African farmers |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 40 grants, those for bananas alone marked in the last column. The table above shows the twelve largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant OPP1091256: https://www.gatesfoundation.org/about/committed-grants/2013/08/opp1091256
- **What it does not show:** how many bananas were grown. See [LIMITS.md](LIMITS.md).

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
