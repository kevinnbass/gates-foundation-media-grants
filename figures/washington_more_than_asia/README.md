# The Gates Foundation committed more money to groups in Washington, D.C. than to groups in all of Asia

![Gates Foundation commitments to grantees in Washington, D.C. and in Asia](CARD.png)

From 1994 to 2026 the Gates Foundation committed $12.35 billion to 618 names with an address in Washington, D.C. Grantees in all 31 countries and territories of Asia on its list have $7.10 billion. The whole list is 42,796 grants and $105.74 billion, so Washington has 11.7% of it, one dollar in nine.

- **The tables behind the card:** [every name in Washington with its sum](tables/washington_names.tsv), [Asia by country](tables/asia_countries.tsv), [both by year](tables/by_year.tsv), and [every number on this page](tables/summary.tsv). The grants themselves: [Washington](tables/washington_grants.tsv), [Asia](tables/asia_grants.tsv).
- **The source:** the foundation's own list of [committed grants](https://www.gatesfoundation.org/about/committed-grants), as updated on December 1, 2026. Address and hash are in [sources.tsv](sources.tsv).
- **What it does not show:** where the money worked. This is the address of the grantee. A group in Washington can run clinics in India. See [LIMITS.md](LIMITS.md).

## It holds without the largest special cases

| Cut | Washington, D.C. | Asia | Times |
| --- | ---: | ---: | ---: |
| Every grant | $12.35 billion | $7.10 billion | 1.74 |
| Washington without the World Bank group, the IMF, the Inter-American Development Bank and the Pan American Health Organization | $10.13 billion | $7.10 billion | 1.43 |
| And without the United Negro College Fund and the GAVI Campaign | $7.67 billion | $7.10 billion | 1.08 |

Asia stays whole in all three rows, with the World Health Organization's country offices and the Islamic Development Bank in it.

## Some of the names in Washington

| Name | Grants | Committed |
| --- | ---: | ---: |
| The One Campaign | 40 | $274.4 million |
| RESULTS Educational Fund | 16 | $142.9 million |
| The Aspen Institute | 105 | $131.5 million |
| Center for Global Development | 56 | $109.1 million |
| New America | 52 | $46.9 million |
| Brookings Institution | 37 | $44.5 million |
| National Governors Association Center for Best Practices | 21 | $34.8 million |
| USAID | 10 | $31.5 million |
| National Public Radio | 12 | $26.1 million |
| Center for American Progress | 24 | $19.3 million |
| American Enterprise Institute | 22 | $10.6 million |

**A second card, the ten grants to USAID itself:**

![The Gates Foundation committed $31.5 million to USAID itself, in ten grants from 2011 to 2023](CARD_usaid.png)

[That card in words](CARD_usaid__ALT.txt). The ten are the rows with the name USAID in [washington_grants.tsv](tables/washington_grants.tsv).

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It recounts every table from the two lists of grants in `tables/`. To take those two lists out of the foundation's whole list again, use the table of all committed grants, `grants_committed.tsv` (its address is in `sources.tsv`):

```sh
python3 -IB build/count.py --from grants_committed.tsv
```

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
