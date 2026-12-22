# The Gates Foundation committed $190 million to toilets, more than half of it for one it calls "reinvented"

![One large number, $190 million, over two bars for the "reinvented" toilet and all others](CARD.png)

The Gates Foundation's own list has 105 grants with the word toilet in the purpose, $189,789,623 together, from 2011 to 2025.

47 of them, $108,796,183, are for what the foundation calls the "reinvented" toilet, one that works without a sewer.

| Committed | Sum | Grantee | Purpose on the list |
| --- | ---: | --- | --- |
| 2025-08 | $9,193,820 | Yixing Eco-Sanitary Manufacture Co., Ltd | To support making household sanitation solutions more affordable and sustainable for low-resource communities through the development of a combustion-based blackwater/greywater household reinvented toilet. |
| 2019-09 | $9,021,945 | Water Research Commission | to support the commercialization and scale of reinvented toilets in South Africa for the benefit of schools and communities who lack dignified and safe sanitation solutions while being gender intentional in all planned activities |
| 2025-06 | $8,549,984 | With Masters Inc | to accelerate the affordability, reliability, and scalability of household reinvented toilets (HRTs) for deployment in developing countries. |
| 2012-07 | $8,522,912 | Population Services International | to demonstrate the potential for market-based solutions to increase sustained access to and use of improved toilet facilities among the poor in Bihar, India allowing them to live healthier, more productive lives |
| 2025-07 | $7,367,431 | Cranfield University | To support making household sanitation solutions more affordable and sustainable for low-resource communities that lack access to a sewer connection, through the development of a combustion-based reinvented household toilet. |
| 2013-11 | $6,344,590 | DSM-Firmenich AG | to bring performing and affordable malodor counteracting solutions to the beneficiaries of the Foundation’s WSH initiatives by making the use of affected toilets a more desirable experience |
| 2024-12 | $6,106,203 | Georgia Tech Research Corporation | to reduce the costs of the Reinvented Toilet to achieve the robustness and affordability necessary for beneficiaries in Low- and Middle-Income Countries |
| 2025-10 | $5,947,043 | Jomoo KITCHEN & BATH Co., Ltd. | To support making household safe sanitation solutions more affordable and sustainable for low-resource communities by increasing the market readiness of a combustion-based reinvented household toilet. |
| 2016-11 | $5,229,644 | Cranfield University | To produce and field test a fully integrated working prototype of the Cranfield Nano Membrane Toilet, a sanitation system designed for household use in slum dwellings in developing countries |
| 2024-11 | $4,996,878 | International Water Association | to support a call for applications for proposals that will increase robustness and reduce costs of Reinvented Toilets to accelerate scaled deployment in low- middle-income countries. |
| 2023-04 | $4,897,699 | Cranfield University | to develop and test a modular circular toilet design for multiple families' usage |
| 2017-11 | $4,550,243 | American National Standards Institute | to support the recognition of an international standard that will facilitate widespread deployment of low-cost, safe, and effective toilets in areas of need worldwide in order to achieve access to adequate and equitable sanitation for all |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 105 grants, the "reinvented" toilet marked in the last column. The table above shows the twelve largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
- **What it does not show:** how many toilets were built. See [LIMITS.md](LIMITS.md).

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
