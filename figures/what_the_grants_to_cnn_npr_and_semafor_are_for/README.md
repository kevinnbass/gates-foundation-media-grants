# The Gates Foundation committed $4.6 million to CNN to report on gender equality

![Gates Foundation grants to CNN, NPR and Semafor, and what each is for](CARD.png)

The Gates Foundation's own list of grants says what each one is for. For CNN it is one grant of $4,600,000, "to report on gender equality with a particular focus on least developed countries". For NPR it is 12 grants with $26,085,165, every one of them for news coverage. For Semafor it is two grants with $6,075,000, both "to convene events".

- **The tables behind the card:** [every grant with its purpose](tables/grants.tsv), [the three totals](tables/newsrooms.tsv) and [what CNN and NPR say about the money](tables/what_they_say.tsv).
- **The source:** the foundation's [committed grants](https://www.gatesfoundation.org/about/committed-grants), the download of the whole list, "Updated 1 December, 2026". Its address and hash are in [sources.tsv](sources.tsv).
- **What it does not show:** what any of the three published, or that a story was changed for the money. CNN and NPR name the foundation as a funder themselves. See [LIMITS.md](LIMITS.md).

## The three newsrooms

| Newsroom | Grants | Committed | First | Last |
| --- | ---: | ---: | --- | --- |
| NPR | 12 | $26,085,165 | February 2000 | November 2023 |
| Semafor | 2 | $6,075,000 | August 2025 | September 2026 |
| CNN | 1 | $4,600,000 | September 2020 | September 2020 |

The list prints CNN as "CNN.com" and NPR as "National Public Radio, Inc.".

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the foundation's own file, download the whole list from the page above and run:

```sh
python3 -IB build/extract.py gates-committed-grants-download.csv
python3 -IB build/count.py --check
```

The foundation replaces the file over time, and the numbers can then differ.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
