# The Gates Foundation committed $77 million to China's health ministry and its centers

![One large number, $77 million, over a cut from the Gates Foundation's own page of one grant, on China as a development partner for Belt and Road Initiative countries](CARD.png)

The Gates Foundation's own list has 14 grants that name a Chinese health commission, the ministry itself or one of its centers, $77,377,070 together, committed from 2007 to 2023: $71.3 million in 8 grants to the ministry itself and $6.1 million in 6 to its centers.

They aren't all of its money for the ministry's centers. The foundation lists two more grants, $1,500,000 and $89,728 (INV-010119 and INV-009826), to the China National Health Development Research Center, which says of itself that it stands directly under the commission. With them it would be $78,966,798.

Most of the $77,377,070 was for HIV and tuberculosis, $59.7 million in three grants. One of the smallest, $150,000 of August 2017, was for a forum "with the purpose of helping China to better fulfill the SDGs and becoming a more effective development partner for Belt and Road Initiative related countries, especially in health related areas".

| Committed | Sum | Name on the list | Purpose on the list |
| --- | ---: | --- | --- |
| 2007-10 | $21,088,689 | National Health and Family Planning Commission | to reduce HIV prevalence and decrease new HIV infections among high risk groups in selected urban areas in China |
| 2009-03 | $19,718,756 | National Health and Family Planning Commission | to develop innovative tools and delivery approaches to improve TB control in China |
| 2015-11 | $18,868,904 | National Health Commission of the People’s Republic of China | to support China to scale-up an innovative TB control program in 3 provinces, thereby providing a model for national scale-up |
| 2017-10 | $7,251,118 | National Health Commission of the People’s Republic of China | to reduce health-related poverty through the improvement of basic healthcare system performance in rural China, and facilitate the sharing of the learning to benefit other developing countries |
| 2022-09 | $4,748,881 | Center for Project Supervision and Management, National Health Commission of the People's Republic of China | to support the rural health revitalization strategy development and people-centered integrated primary healthcare model development to reduce the poverty due to illness |
| 2017-11 | $1,710,656 | National Health Commission of the People’s Republic of China | to improve the nutrition and health of Children in poor areas |
| 2008-05 | $1,300,000 | National Health and Family Planning Commission | to support emergency relief activities for the Sichuan earthquake |
| 2017-11 | $1,254,666 | National Health Commission of the People’s Republic of China | to enhance China’s capacity on engagement of Global Health Governance and Health Diplomacy |
| 2022-08 | $760,400 | Health Human Resources Development Center, National Health Commission | to strengthen China's capacity for global health |
| 2016-11 | $150,000 | International Health Exchange and Cooperation Center, National Health and Family Planning Commission of People's Republic of China | to support the organization of a health and medical symposium with the purpose of helping China become a more effective development partner for Sub-Saharan Africa to accelerate achievement of sustainable development goals |
| 2017-08 | $150,000 | International Health Exchange and Cooperation Center, National Health and Family Planning Commission of People's Republic of China | to support the organization of the Forum with the purpose of helping China to better fulfill the SDGs and becoming a more effective development partner for Belt and Road Initiative related countries, especially in health related areas |
| 2018-07 | $150,000 | International Health Exchange and Cooperation Center, National Health and Family Planning Commission of People's Republic of China | to support the organization of the high-level meeting event which is a platform for promoting China-Africa health cooperation |
| 2007-08 | $125,000 | National Health and Family Planning Commission | to support the establishment of a counterpart office at the State Council AIDS Working Committee Office (SCAWCO) |
| 2023-08 | $100,000 | Population Culture Development Center of the National Health Commission | To support sharing China primary health care (PHC) development experience with other Low-and-middle-income countries (LMICs) to improve access to essential healthcare services worldwide. |

**A second card, two of the fourteen:**

![$1.25 million to China's health ministry for "Health Diplomacy"](CARD_health_diplomacy.png)

[That card in words](CARD_health_diplomacy__ALT.txt).

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 14 grants that name a Chinese health commission, with the ministry and its centers told apart in the last column
  - [research_center.tsv](tables/research_center.tsv): the two more grants, to the China National Health Development Research Center
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant OPP1180271: https://www.gatesfoundation.org/about/committed-grants/2017/08/opp1180271
  - Gates Foundation, the page of grant INV-009447: https://www.gatesfoundation.org/about/committed-grants/2017/11/inv-009447
  - Gates Foundation, committed grants, the download of the whole list, "Updated 15 December, 2026", for the two more grants: https://www.gatesfoundation.org/about/committed-grants/download
  - China National Health Development Research Center, what it says of itself (in Chinese): https://www.nhei.cn/nhei/c100002/ttlist.shtml
- **What it does not show:** that a grant changed any decision of the ministry. See [LIMITS.md](LIMITS.md).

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
