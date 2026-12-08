# Reproduce GR4: Media grants by the region each grant is labelled as serving

Posted on X on Dec. 7, 2026, 7:16 PM CST (2026-12-08T01:16:13Z): https://x.com/kevinnbass/status/2130109157353357695. The picture is `figure.png` in this folder, SHA-256 `c7dbadae4b96e5fdaf148db75a9503048ad3b9c35a68f9a732fb5a94c8d284aa` (also in `SHA256SUMS`). These are directions for an agent; run every command from the repository root. No step needs the network.

## What the figure counts

The media grants (exact listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media producer), by the region each grant is labelled as serving (column `region_served`, as the list prints it). A grant labelled as serving several regions is divided equally among them. Where the grantee is located is the country the list prints on the grant's own row (column `country`); `derive.py` holds the map of countries to regions and groups, by my count. A grant is in the region when that country lies in the region it is labelled as serving.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and update line |
| `posted/GR4-region-served-four-regions/input/record_as_drawn.tsv` | `65120da628e6b0e317096b7049fd830bc67e671bb382db8537e1c06aeea8077f` | the record the builder draws every text from (the figure's rows of its original record; text as printed) |

`posted/common/committed_media.py` joins the two tables of `data/committed/` on the exact listed grantee name. The builder draws every text from `input/record_as_drawn.tsv`; `record.tsv` binds each number in it to `facts.tsv`.

## Commands

```sh
python3 -I reproduce_posted.py --verify-files --figure GR4
python3 -I reproduce_posted.py --figure GR4
python3 -I reproduce_posted.py --figure GR4 --self-test
```

The second command recounts the figure from `data/committed/` (`derive.py`), writes its page without a browser (`build/build.py --page-only`) and compares, as listed below. Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED` (exit 1). The third adds a dollar to one counted grant in a copy of `data/committed/` and must end `NOT REPRODUCED`. Python 3.10 or newer; the standard library only.

The same steps by hand:

```sh
python3 -I -B posted/GR4-region-served-four-regions/derive.py --out out/by-hand/gr4
cmp out/by-hand/gr4/facts.tsv posted/GR4-region-served-four-regions/facts.tsv && cmp out/by-hand/gr4/rows.tsv posted/GR4-region-served-four-regions/rows.tsv
python3 -I -B posted/GR4-region-served-four-regions/build/build.py --out out/by-hand/gr4/page --page-only
sha256sum out/by-hand/gr4/page/*.html   # compare with posted/GR4-region-served-four-regions/expected/page.sha256
```

To render the picture as well, use a Python with Playwright for Python and its Chromium, and Pillow:

```sh
python3 -I reproduce_posted.py --figure GR4 --render
```

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `7ab972dd4a4bb53118a3f54efd116e5a5e93b48c252a1f06de0cb718a6b1e5bd` |
| `rows.tsv` (from `derive.py`) | `8bbe0fd69d3750749183616d280a3668968440b39734dd0754b3353d6220f2f8` |
| `figure.html` (from `build.py --page-only`) | `f175180a8ed35f7f4bd62edb5585988c7f89397dd4d17188f02c6dd861478f55` |

`facts.tsv` holds 143 facts: every number and name the figure states, with how it is counted. `rows.tsv` holds the 524 grant rows the figure counts.

## Levels

1. Tables: `facts.tsv`, `rows.tsv` are recounted byte for byte from `data/committed/`. Reached.
2. Record: every number printed on the picture is bound to a fact, and every element of the page has the text `record.tsv` gives. Reached.
3. Page: the page is byte-identical to the page the posted picture was rendered from (`expected/page.sha256`). Reached.
4. Picture: the picture was rendered from this page by Playwright for Python 1.62.0 with its Chrome Headless Shell 151.0.7922.34. That browser could not be run for this tree. This tree was rendered with Google Chrome 158.0.8127.88 through the same Playwright: `figure.png` has the posted size, and 851,186 of its 9,000,000 pixels differ; side by side with the posted picture: the same lines of text and the same layout as the posted picture; the text is drawn slightly wider (`expected/render_check.tsv`; seen side by side by the model that built this tree, not by a person). The render also depends on the machine's font configuration (its hinting and sub-pixel settings), even though the page embeds its fonts. Pixel identity is expected only with the original browser, since the page is the same; with another browser, judge the picture by levels 1 to 3, which fix every number, every word and every mark, and use the render to look. `--render` requires a successful render at the posted size and reports the rest; it does not decide the verdict on pixels.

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
- the record it draws from is `input/record_as_drawn.tsv`: the rows of this figure from the original record, columns id and text_or_value (its other columns cite the original working files and are left out); the function that reads it is copied into `build.py` from the original `verify.py`.

## Not checked

No person checked the figure or its tables. The counts were recounted by script from the published tables; the classification of grantees is the author's, by my count, as described in [METHOD.md](../../METHOD.md).
