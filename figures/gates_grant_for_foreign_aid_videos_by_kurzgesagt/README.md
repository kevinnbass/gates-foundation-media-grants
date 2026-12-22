# The Gates Foundation committed $2.5 million to the science channel Kurzgesagt for videos on what foreign aid has done

![One large number, $2.5 million, over a cut from the Gates Foundation's own page of the grant](CARD.png)

In September 2025 the Gates Foundation committed $2,509,557 to Kurzgesagt, a science channel on YouTube. The purpose on its list: "To produce video explainers on health and development that showcase how ODA commitments have saved and are improving lives of the world's most vulnerable populations." ODA is official development assistance, foreign aid. An earlier grant is of November 2015, $570,000.

The channel names the foundation on its own sponsors page: "In 2025, we received a generous grant from the Gates Foundation to support our mission of creating free & independently produced videos to educate the public."

| Committed | Sum | Purpose on the list |
| --- | ---: | --- |
| 2025-09 | $2,509,557 | To produce video explainers on health and development that showcase how ODA commitments have saved and are improving lives of the world's most vulnerable populations. |
| 2015-11 | $570,000 | to advocate and communicate for increased and effective global health research and development funding through digital storytelling |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): both grants of the Gates Foundation to the channel
  - [words.tsv](tables/words.tsv): the words quoted here and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Foundation, the page of grant INV-089083: https://www.gatesfoundation.org/about/committed-grants/2025/09/inv-089083
  - Kurzgesagt, Sponsors, read December 22, 2026, Central time: https://kurzgesagt.org/sponsors
- **What it does not show:** that the foundation wrote a video or changed one. The channel says that its videos are independently produced. See [LIMITS.md](LIMITS.md).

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
