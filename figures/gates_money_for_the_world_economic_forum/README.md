# The Gates Foundation committed $8.3 million to the World Economic Forum, the club that meets in Davos

![One large number, $8.3 million, over a cut from the Gates Foundation's own page of the newest grant](CARD.png)

The Gates Foundation's own list has 8 grants to the World Economic Forum, $8,297,168 together, from 2002 to 2026. The newest is of November 2026, $1,970,000.

The Forum holds its annual meeting in Davos ([Wikipedia](https://en.wikipedia.org/wiki/World_Economic_Forum)).

| Committed | Sum | Purpose on the list |
| --- | ---: | --- |
| 2023-11 | $3,000,000 | To develop the Global Alliance for Women’s Health, the first multisector global platform for women's health centered on the undeniable evidence that investing in women’s health is the best investment to make for societies & economies. |
| 2026-11 | $1,970,000 | to improve women's health outcomes globally by supporting a multi-stakeholder platform to strengthen the evidence base, mobilize public and private investment, and accelerate adoption of high-impact health innovations for women and girls. |
| 2005-11 | $998,200 | to increase the quantity and quality of private sector activities in TB and Malaria through the Global Health Initiative |
| 2020-11 | $729,051 | to support a national policy platform for ag innovation and value chain development |
| 2007-12 | $554,893 | to explore models of private sector engagement to promote sustainable and long-term agricultural development through the Business Alliance Against Chronic Hunger |
| 2008-01 | $500,024 | to increase the quantity and quality of private sector activities in Tuberculosis and Malaria |
| 2002-12 | $500,000 | to foster greater business engagement globally in the fight against HIV/AIDS, TB and Malaria |
| 2013-10 | $45,000 | to support an Urban Anthologies project that aims to equip city leaders and major urban stakeholders in regions facing urbanization challenges with easy-to-understand knowledge to support their cities |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 8 grants
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant INV-109996: https://www.gatesfoundation.org/about/committed-grants/2026/11/inv-109996
  - Wikipedia, World Economic Forum: https://en.wikipedia.org/wiki/World_Economic_Forum
- **What it does not show:** that any of it was for the meeting in Davos. See [LIMITS.md](LIMITS.md).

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
