# Reproduce GO1: The ten news outlets with the most committed

Posted on X on Dec. 7, 2026, 12:08 PM CST (2026-12-07T18:08:41Z): https://x.com/kevinnbass/status/2130001566719430705. The picture is `figure.png` in this folder, SHA-256 `d1d955c288af2e543aaf1f2e7bbefd9aea02931008b0916dc8a9575d7929c4dc` (also in `SHA256SUMS`). These are directions for an agent; run every command from the repository root. No step needs the network.

## What the figure counts

The media grants are the grants on the Gates Foundation's list of committed grants whose exact listed grantee name is classed, by my count, as a news outlet, a journalism organisation or another media producer (`data/committed/grantee_classification.tsv`). Grants are summed by the organisation they are grouped under (column `display_name`). The bars are the news outlets with the largest totals committed, largest first; the note under the bars names one grant and quotes its purpose as the list prints it.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and update line |
| `posted/GO1-top-ten-news-outlets/input/values.json` | `2bb0c42a2bc51ad6ae17155fe77967c31212e9c2b2b4c7886695f9292e6fb776` | the values the builder reads (the keys of the figure's original recount) |

`posted/common/committed_media.py` joins the two tables of `data/committed/` on the exact listed grantee name. `input/values.json` is not an input in the strict sense: `derive.py` writes it, and the check below requires the written file to equal the one here.

## Commands

```sh
python3 -I reproduce_posted.py --verify-files --figure GO1
python3 -I reproduce_posted.py --figure GO1
python3 -I reproduce_posted.py --figure GO1 --self-test
```

The second command recounts the figure from `data/committed/` (`derive.py`), writes its page without a browser (`build/build.py --page-only`) and compares, as listed below. Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED` (exit 1). The third adds a dollar to one counted grant in a copy of `data/committed/` and must end `NOT REPRODUCED`. Python 3.10 or newer; the standard library only.

The same steps by hand:

```sh
python3 -I -B posted/GO1-top-ten-news-outlets/derive.py --out out/by-hand/go1
cmp out/by-hand/go1/facts.tsv posted/GO1-top-ten-news-outlets/facts.tsv && cmp out/by-hand/go1/rows.tsv posted/GO1-top-ten-news-outlets/rows.tsv
cmp out/by-hand/go1/input/values.json posted/GO1-top-ten-news-outlets/input/values.json
python3 -I -B posted/GO1-top-ten-news-outlets/build/build.py --out out/by-hand/go1/page --page-only
sha256sum out/by-hand/go1/page/*.html   # compare with posted/GO1-top-ten-news-outlets/expected/page.sha256
```

To render the picture as well, use a Python with Playwright for Python and its Chromium, and Pillow:

```sh
python3 -I reproduce_posted.py --figure GO1 --render
```

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `368dca4be47dc9f8e0cf2bbd4bbb38877ebe24792cd9eabfe6eba8915430ea5d` |
| `rows.tsv` (from `derive.py`) | `772323dce49943a73af1169d8655050e683f79c45f4ffa3fbe8ed4929f72f556` |
| `input/values.json` (from `derive.py`) | `2bb0c42a2bc51ad6ae17155fe77967c31212e9c2b2b4c7886695f9292e6fb776` |
| `figure.html` (from `build.py --page-only`) | `4eb9f72f1b04ff6d36c3b645a49cb7be13d314e42dddb8c8cb03bb7a6105d2cd` |

`facts.tsv` holds 64 facts: every number and name the figure states, with how it is counted. `rows.tsv` holds the 81 grant rows the figure counts.

## Levels

1. Tables: `facts.tsv`, `rows.tsv` and `input/values.json` are recounted byte for byte from `data/committed/`. Reached.
2. Record: every number printed on the picture is bound to a fact, and every element of the page has the text `record.tsv` gives. Reached.
3. Page: the page is byte-identical to the page the posted picture was rendered from (`expected/page.sha256`). Reached.
4. Picture: the picture was rendered from this page by Playwright for Python 1.62.0 with its Chrome Headless Shell 151.0.7922.34. That browser could not be run for this tree. This tree was rendered with Google Chrome 158.0.8127.88 through the same Playwright: `figure.png` has the posted size, and 507,145 of its 9,000,000 pixels differ; side by side with the posted picture: the same lines of text and the same layout as the posted picture; the text is drawn slightly wider (`expected/render_check.tsv`; seen side by side by the model that built this tree, not by a person). The render also depends on the machine's font configuration (its hinting and sub-pixel settings), even though the page embeds its fonts. Pixel identity is expected only with the original browser, since the page is the same; with another browser, judge the picture by levels 1 to 3, which fix every number, every word and every mark, and use the render to look. `--render` requires a successful render at the posted size and reports the rest; it does not decide the verdict on pixels.

## Checking every element of the picture

`record.tsv` has one row per element: its id on the page (`data-el`), its kind, its text as printed, the facts it states (`key|format`, checked by `posted/common/record_check.py`: the fact's value in that format must appear in the text), any number of fixed wording with its source, and where in this repository it comes from. Rows of kind `mark` describe drawn shapes (bars, segments, markers, ribbons, flows, underlines) with the facts their sizes come from. To check an element by hand, find its row, look up each cited key in `facts.tsv`, and follow the key's `how` column to the rows of `data/committed/` (`rows.tsv` lists them).

## The quoted purposes

`quotes.tsv` holds the 1 purpose the figure quotes, exactly as it prints it, with the grant id. The purpose column of the list is not published in this repository, so these are the only purposes here. To compare them with the foundation's list, obtain its download from the address in `data/committed/SOURCE.tsv` (`https://www.gatesfoundation.org/about/committed-grants/download`); the copy the figures used has SHA-256 `e44ef7ff098a9e9908b8062e70383f656459ab97b1ba8e3688544ffa1a07da6c`, and a later download can differ. Then:

```sh
python3 -I -B posted/common/check_quotes.py <the download> posted/GO1-top-ten-news-outlets/quotes.tsv
```

The last line is `QUOTES MATCH` or `QUOTES DIFFER`. The builder of this tree ran it on the saved copy named in `SOURCE.tsv` and it ended `QUOTES MATCH`.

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
- `figspecs.py` reads `input/values.json` (written by `derive.py`) in place of the original recount, with the same keys;
- `figlib.py` makes the output folder if it is missing.

## Not checked

No person checked the figure or its tables. The counts were recounted by script from the published tables; the classification of grantees is the author's, by my count, as described in [METHOD.md](../../METHOD.md).
