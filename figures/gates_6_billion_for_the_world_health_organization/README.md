# The Gates Foundation committed $6 billion to the World Health Organization, and only one name on its list has more

![One large number, $6 billion, over three bars for Gavi, the World Health Organization and the Global Fund](CARD.png)

The Gates Foundation's own list has 730 grants to the World Health Organization with its country and regional offices, $6,051,457,052 together, from 1998 to 2026.

Only Gavi, the vaccine alliance, has more, $6.5 billion. The Global Fund is third with $4.9 billion.

| Place | Name | Grants | Committed |
| --- | --- | --- | ---: |
| 1 | GAVI Alliance | 12 | $6,455,053,084 |
| 2 | World Health Organization, all offices | 730 | $6,051,457,052 |
| 3 | The Global Fund to Fight AIDS, Tuberculosis and Malaria | 50 | $4,871,233,624 |
| 4 | PATH | 464 | $3,303,363,724 |
| 5 | University of Washington Foundation | 409 | $2,164,412,038 |
| 6 | United States Fund for UNICEF | 294 | $2,142,825,783 |
| 7 | The Rotary Foundation of Rotary International | 10 | $1,898,746,700 |
| 8 | International Bank for Reconstruction and Development | 257 | $1,827,856,781 |
| 9 | Gates Medical Research Institute | 3 | $1,322,971,140 |
| 10 | United Negro College Fund, Inc. | 41 | $1,318,312,141 |

- **The tables behind the card:**
  - [largest_names.tsv](tables/largest_names.tsv): the ten largest names on the list, the offices of the World Health Organization joined
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
- **What it does not show:** that the foundation decides what the organization does. Governments together give it more. See [LIMITS.md](LIMITS.md).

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
