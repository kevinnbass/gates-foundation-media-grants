# Reproduce GS5: Committed to media organisations since January 2025 (two panels)

Posted on X on Dec. 7, 2026, 12:21 PM CST (2026-12-07T18:21:46Z): https://x.com/kevinnbass/status/2130004860326285556. The picture is `two_panels.png` in this folder, SHA-256 `5086b4f3fc8619218b7b14bc65c232f90a252aace171de8a2183af331cadb15d` (also in `SHA256SUMS`). These are directions for an agent; run every command from the repository root. No step needs the network.

`list_panel.png` beside it is the right-hand list of the same post drawn alone, as its builder rendered it in the same run; it was not posted by itself.

## What the figure counts

The media grants (exact listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media producer) dated January 2025 or later, that is, whose `year` is 2025 or 2026. The list panel has one line per organisation and year: the sum committed in that year's grants, largest first, ties by name; an organisation with grants in both years is under each. The left panel redraws the card of the same numbers.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and update line |
| `posted/GS5-committed-since-january-2025/input/values.json` | `e034f60a7e9f92ac1beb252dbb536b3b3313a0535d7a5e62703556feae797826` | the values the builder reads (the keys of the figure's original recount) |

`posted/common/committed_media.py` joins the two tables of `data/committed/` on the exact listed grantee name. `input/values.json` is not an input in the strict sense: `derive.py` writes it, and the check below requires the written file to equal the one here.

## Commands

```sh
python3 -I reproduce_posted.py --verify-files --figure GS5
python3 -I reproduce_posted.py --figure GS5
python3 -I reproduce_posted.py --figure GS5 --self-test
```

The second command recounts the figure from `data/committed/` (`derive.py`), writes its page without a browser (`build/build.py --page-only`) and compares, as listed below. Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED` (exit 1). The third adds a dollar to one counted grant in a copy of `data/committed/` and must end `NOT REPRODUCED`. Python 3.10 or newer; the standard library only.

The same steps by hand:

```sh
python3 -I -B posted/GS5-committed-since-january-2025/derive.py --out out/by-hand/gs5
cmp out/by-hand/gs5/facts.tsv posted/GS5-committed-since-january-2025/facts.tsv && cmp out/by-hand/gs5/rows.tsv posted/GS5-committed-since-january-2025/rows.tsv
cmp out/by-hand/gs5/input/values.json posted/GS5-committed-since-january-2025/input/values.json
python3 -I -B posted/GS5-committed-since-january-2025/build/build.py --out out/by-hand/gs5/page --page-only
sha256sum out/by-hand/gs5/page/*.html   # compare with posted/GS5-committed-since-january-2025/expected/page.sha256
```

To render the picture as well, use a Python with Playwright for Python and its Chromium, and Pillow:

```sh
python3 -I reproduce_posted.py --figure GS5 --render
```

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `e423e319dbf6720e9862b015a0f8d997323cb69c17856fa217b8638307673faf` |
| `rows.tsv` (from `derive.py`) | `a7e8a04ac38e95fa465adc02a6ccc1262b73adb8452f91daa1b2a89a0901102d` |
| `input/values.json` (from `derive.py`) | `e034f60a7e9f92ac1beb252dbb536b3b3313a0535d7a5e62703556feae797826` |
| `two_panels.html` (from `build.py --page-only`) | `b9e410eb8c01540199be4b777f5b3bf7fdcbd3a10646cd2be42c449be77f43c0` |
| `list_panel.html` (from `build.py --page-only`) | `3b0818d9606a07bc275911cc2621016ee0a8b71c514ab8452b3161663408a316` |

`facts.tsv` holds 262 facts: every number and name the figure states, with how it is counted. `rows.tsv` holds the 64 grant rows the figure counts.

## Levels

1. Tables: `facts.tsv`, `rows.tsv` and `input/values.json` are recounted byte for byte from `data/committed/`. Reached.
2. Record: every number printed on the picture is bound to a fact, and every element of the page has the text `record_two_panels.tsv` gives (`record_list_panel.tsv` for the list panel). Reached.
3. Page: the page is byte-identical to the page the posted picture was rendered from (`expected/page.sha256`). Reached.
4. Picture: the picture was rendered from this page by Playwright for Python 1.62.0 with its Chrome Headless Shell 151.0.7922.34. That browser could not be run for this tree. This tree was rendered with Google Chrome 158.0.8127.88 through the same Playwright: `two_panels.png` has the posted size, and 659,638 of its 9,000,000 pixels differ; side by side with the posted picture: the same lines of text and the same layout as the posted picture; the text is drawn slightly wider; `list_panel.png` has the posted size, and 736,216 of its 7,875,000 pixels differ; side by side with the posted picture: the same lines of text and the same layout as the posted picture; the text is drawn slightly wider (`expected/render_check.tsv`; seen side by side by the model that built this tree, not by a person). The render also depends on the machine's font configuration (its hinting and sub-pixel settings), even though the page embeds its fonts. Pixel identity is expected only with the original browser, since the page is the same; with another browser, judge the picture by levels 1 to 3, which fix every number, every word and every mark, and use the render to look. `--render` requires a successful render at the posted size and reports the rest; it does not decide the verdict on pixels.

## Checking every element of the picture

`record_two_panels.tsv`, and `record_list_panel.tsv` for the list panel, has one row per element: its id on the page (`data-el`), its kind, its text as printed, the facts it states (`key|format`, checked by `posted/common/record_check.py`: the fact's value in that format must appear in the text), any number of fixed wording with its source, and where in this repository it comes from. Rows of kind `mark` describe drawn shapes (bars, segments, markers, ribbons, flows, underlines) with the facts their sizes come from. To check an element by hand, find its row, look up each cited key in `facts.tsv`, and follow the key's `how` column to the rows of `data/committed/` (`rows.tsv` lists them).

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
- `build.py` reads `input/values.json` (written by `derive.py`) in place of the original recount, with the same keys;
- the original second route, a comparison with another table of the same lines, is left out: `derive.py` and `reproduce_posted.py` do that check here;
- the Inter files come from `fonts/` in place of the system's Inter package; `fonts/Inter-ExtraBold.otf` was added for this figure (the same file as the system's).

## Not checked

No person checked the figure or its tables. The counts were recounted by script from the published tables; the classification of grantees is the author's, by my count, as described in [METHOD.md](../../METHOD.md).
