# Reproduce GR2: Media grants filed under Global Policy and Advocacy

Posted on X on Dec. 7, 2026, 10:25 PM CST (2026-12-08T04:25:41Z): https://x.com/kevinnbass/status/2130156838993776645. The picture is `figure.png` in this folder, SHA-256 `8ffe734f48398ace1524cce40ea2b5ad9864171a4aedd232831ed0383f4f9645` (also in `SHA256SUMS`). These are directions for an agent; run every command from the repository root. No step needs the network.

## What the figure counts

The grants to news outlets and journalism organisations (exact listed grantee name classed, by my count, in one of those two classes), by the division the list files each grant under (column `division`, as the list prints it). A grant filed under several divisions is divided equally among them; sums are exact fractions, printed to the nearest dollar (half to even). The line under the title divides every grant of the whole list the same way. The note counts the third class, other media producers, the same way.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and update line |
| `posted/GR2-filed-under-global-policy-and-advocacy/input/record_as_drawn.tsv` | `d7c7cbdae427b317015e76840a5460b25a6a316410d796d3fd59196881aa6ce0` | the record the builder draws every text from (the figure's rows of its original record; text as printed) |

`posted/common/committed_media.py` joins the two tables of `data/committed/` on the exact listed grantee name. The builder draws every text from `input/record_as_drawn.tsv`; `record.tsv` binds each number in it to `facts.tsv`.

## Commands

```sh
python3 -I reproduce_posted.py --verify-files --figure GR2
python3 -I reproduce_posted.py --figure GR2
python3 -I reproduce_posted.py --figure GR2 --self-test
```

The second command recounts the figure from `data/committed/` (`derive.py`), writes its page without a browser (`build/build.py --page-only`) and compares, as listed below. Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED` (exit 1). The third adds a dollar to one counted grant in a copy of `data/committed/` and must end `NOT REPRODUCED`. Python 3.10 or newer; the standard library only.

The same steps by hand:

```sh
python3 -I -B posted/GR2-filed-under-global-policy-and-advocacy/derive.py --out out/by-hand/gr2
cmp out/by-hand/gr2/facts.tsv posted/GR2-filed-under-global-policy-and-advocacy/facts.tsv && cmp out/by-hand/gr2/rows.tsv posted/GR2-filed-under-global-policy-and-advocacy/rows.tsv
python3 -I -B posted/GR2-filed-under-global-policy-and-advocacy/build/build.py --out out/by-hand/gr2/page --page-only
sha256sum out/by-hand/gr2/page/*.html   # compare with posted/GR2-filed-under-global-policy-and-advocacy/expected/page.sha256
```

To render the picture as well, use a Python with Playwright for Python and its Chromium, and Pillow:

```sh
python3 -I reproduce_posted.py --figure GR2 --render
```

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `2bd9110b38d2576e4859d1a096bc49025beb0c1f20e5c09a805ce181364e4cc2` |
| `rows.tsv` (from `derive.py`) | `fd022c49f1989907320675f2f1e5735113c1940ed538f024b9dc8dde00873c18` |
| `figure.html` (from `build.py --page-only`) | `e1d85316c362147f0742942895867f63c3399e954a9e74aa68f17d6f7bb1c642` |

`facts.tsv` holds 148 facts: every number and name the figure states, with how it is counted. `rows.tsv` holds the 396 grant rows the figure counts.

## Levels

1. Tables: `facts.tsv`, `rows.tsv` are recounted byte for byte from `data/committed/`. Reached.
2. Record: every number printed on the picture is bound to a fact, and every element of the page has the text `record.tsv` gives. Reached.
3. Page: the page is byte-identical to the page the posted picture was rendered from (`expected/page.sha256`). Reached.
4. Picture: the picture was rendered from this page by Playwright for Python 1.62.0 with its Chrome Headless Shell 151.0.7922.34. That browser could not be run for this tree. This tree was rendered with Google Chrome 158.0.8127.88 through the same Playwright: `figure.png` has the posted size, and 794,017 of its 8,242,500 pixels differ; side by side with the posted picture: one line breaks at another place: the line under the title; everything else as posted, the text drawn slightly wider (`expected/render_check.tsv`; seen side by side by the model that built this tree, not by a person). The render also depends on the machine's font configuration (its hinting and sub-pixel settings), even though the page embeds its fonts. Pixel identity is expected only with the original browser, since the page is the same; with another browser, judge the picture by levels 1 to 3, which fix every number, every word and every mark, and use the render to look. `--render` requires a successful render at the posted size and reports the rest; it does not decide the verdict on pixels.

## Checking every element of the picture

`record.tsv` has one row per element: its id on the page (`data-el`), its kind, its text as printed, the facts it states (`key|format`, checked by `posted/common/record_check.py`: the fact's value in that format must appear in the text), any number of fixed wording with its source, and where in this repository it comes from. Rows of kind `mark` describe drawn shapes (bars, segments, markers, ribbons, flows, underlines) with the facts their sizes come from; rows of kind `input` bind the numbers the builder reads from `input/record_as_drawn.tsv` to `facts.tsv`. To check an element by hand, find its row, look up each cited key in `facts.tsv`, and follow the key's `how` column to the rows of `data/committed/` (`rows.tsv` lists them).

## What a difference means

- `derive.py` output differs: a table of `data/committed/` or the folder's input is not the one published here, or the rule changed. The first differing line of `facts.tsv` names the fact.
- The page differs while the tables match: the build script, an input of the folder or a font file changed (compare `expected/*-without-fonts.html` with the new page after the same replacement of the font data).
- `record_check` fails: a printed number is not the fact it cites, or a number on the picture has no source.
- Only the picture differs: the browser differs (level 4).

## Changes made to the build script

The scripts in `build/` are the ones the figure was built with, changed only as running from this repository needs:

- the output folder is named with `--out` (the original wrote into its own folder);
- `--page-only` writes the page and stops before the browser (the page is the level checked without a browser);
- the browser is Playwright's own Chromium unless `POSTED_CHROMIUM` names an executable, and `TMPDIR` is left to the caller when `POSTED_TMPDIR` is set;
- the fonts are read from the repository's `fonts/` folder (the same files the figure was drawn with);
- comments, and source notes that the builder writes only to its own elements table, that named the working files of the original build were reworded; no drawn text changed (the page is byte-identical);
- this copy of the builder draws this figure only;
- the record it draws from is `input/record_as_drawn.tsv`: the rows of this figure from the original record, columns id, figure, text and kind, with the notes in brackets of the kind column left out; the elements table gives the record's kind in place of its original source.

## Not checked

No person checked the figure or its tables. The counts were recounted by script from the published tables; the classification of grantees is the author's, by my count, as described in [METHOD.md](../../METHOD.md).
