# The Gates Foundation committed more than $900 million to the CDC, the NIH, the FDA and their foundations

![Gates Foundation commitments to the NIH, the CDC, the FDA and the foundation beside each](CARD.png)

From 1999 to 2026 the Gates Foundation committed $919.1 million in 198 grants to three federal health agencies and to the three private foundations that Congress set up beside them.

| | To its foundation | To the agency itself |
| --- | ---: | ---: |
| National Institutes of Health (NIH) | $541.8 million | $121.7 million |
| Centers for Disease Control and Prevention (CDC) | $216.2 million | $35.2 million |
| Food and Drug Administration (FDA) | $1.2 million | $3.0 million |
| All three | $759.1 million | $160.0 million |

Without the largest single grant, $200.8 million to the NIH's foundation in 2003, it is $718.3 million.

- **The tables behind the card:** [every grant](tables/grants.tsv), [the sums](tables/sums.tsv), [by year](tables/by_year.tsv), [the 22 grants to the TB Alliance](tables/tb_alliance_grants.tsv), [the three laws](tables/the_three_laws.tsv), [the FDA's review](tables/the_fda_review.tsv).
- **The source:** the foundation's own list of [committed grants](https://www.gatesfoundation.org/about/committed-grants), as updated on December 1, 2026, the United States Code, and the FDA's papers on one drug. Addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** that a grant changed any decision of an agency. See [LIMITS.md](LIMITS.md).

## The three foundations

Congress had each of them set up by law. Each law says that the foundation "shall not be an agency or instrumentality" of the government, and each lets it take gifts.

| Foundation | Law | On gifts |
| --- | --- | --- |
| Foundation for the National Institutes of Health | [42 U.S.C. 290b](https://www.govinfo.gov/link/uscode/42/290b) | "may solicit and accept gifts, grants, and other donations" |
| CDC Foundation, in the law the National Foundation for the CDC | [42 U.S.C. 280e-11](https://www.govinfo.gov/link/uscode/42/280e-11) | "Accept and administer donations to the Foundation" |
| Reagan-Udall Foundation for the FDA | [21 U.S.C. 379dd](https://www.govinfo.gov/link/uscode/21/379dd) | "may solicit and accept on behalf of the Foundation, any funds, gifts, grants [...] including from private entities" |

## One grant, one FDA division, one drug

| Day | What the record says |
| --- | --- |
| October 2014 | The Gates Foundation commits $315,866 over 28 months to the Reagan-Udall Foundation, "to support a mid- to senior-level Fellow in the relevant FDA review division, namely the Division of Anti-Infective Products, to work on specific regulatory science challenges in TB drug and drug regimens" ([the grant](https://www.gatesfoundation.org/about/committed-grants/2014/10/opp1118304)) |
| December 14, 2018 | The TB Alliance applies to the FDA for approval of pretomanid, a tuberculosis drug |
| August 13, 2019 | The Division of Anti-Infective Products completes its review |
| August 14, 2019 | The FDA approves pretomanid, as part of a treatment with two other drugs |

The same list has $549.7 million in 22 grants to the TB Alliance, $436.4 million of it committed before the approval. The TB Alliance is a nonprofit that develops tuberculosis drugs. No paper read here shows that the fellow worked on pretomanid.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It counts every number of this page again from the grants in `tables/`. To take those grants out of the foundation's whole list again, download the list (its address is in `sources.tsv`) and run:

```sh
python3 -IB build/extract.py --list committed-grants.csv
```

`extract.py` also lists every grantee whose website belongs to one of the agencies or foundations and is not in the count. The foundation replaces its list over time, so a later list can give other numbers.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
