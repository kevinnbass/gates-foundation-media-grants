# Reproduce GQ1: Six of its media grants in the foundation's own words

Posted on X on Dec. 7, 2026, 9:55 PM CST (2026-12-08T03:55:18Z): https://x.com/kevinnbass/status/2130149194673332262. The picture is `figure.png` in this folder, SHA-256 `ee9b81949dff1254d0834618e4e70dcd4085852560bdf0a8edea626444fb430f` (also in `SHA256SUMS`). These are directions for an agent; run every command from the repository root. No step needs the network.

## What the figure counts

Six of the foundation's media grants, chosen by the figure's author for the plainness of their words: a selection, not a sample (`input/six.json`). Each cell is a crop of the foundation's own page for the grant, as a browser drew it, with the words in `input/six.json` underlined in red; the label above it gives the organisation, the amount committed and the month, from `data/committed/`.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and update line |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S1.png` | `ce3d50e5b2fbd89f80ce6bd326be3ddf9973327e08c62c9179279b71f726d29c` | crop of the foundation's grant page INV-055778 (CSS box 30,0,1250,898.3125 at device scale 2) from a capture fetched 2026-12-07T18:25:02Z, capture SHA-256 d36f58ab5fefc382624965186d071cac676e628e8441c93c786c3e1ff2277b43 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S2.png` | `c1833315dae705b238b8de42637d9cf6c9d72844716db0f0de71b44dd5c3afa5` | crop of the foundation's grant page INV-069777 (CSS box 30,0,1250,946.3125 at device scale 2) from a capture fetched 2026-12-07T18:25:08Z, capture SHA-256 8ab7773d75c62d88c17b9ef4d9e5e4928299808d50f97f0aafc8dcae79cc13f9 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S3.png` | `3d317dd2fb2b22a54cf2b916845efc64008744d859d0f3e6bc108fc95b3fe4a9` | crop of the foundation's grant page INV-010022 (CSS box 30,0,1250,859.921875 at device scale 2) from a capture fetched 2026-12-07T18:25:13Z, capture SHA-256 a32bb0f223b62b926a8b19c4113c2f97d138471c4708172fe97622b8a5cd2045 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S4.png` | `ff6e0ecefd65813cbc04bc0b6581a1001089a7ccb7af6ed8259401f254131804` | crop of the foundation's grant page OPP1203372 (CSS box 30,0,1250,936.703125 at device scale 2) from a capture fetched 2026-12-07T18:25:23Z, capture SHA-256 ab70da8cb6183b2fbd30f71cdd0effc183eb7b8ded911784218fc9b53691cc0b |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S5.png` | `dda39f9d376df16d80bb7e7540165571a5e6042d06eb632b6b0c05085d0b835c` | crop of the foundation's grant page OPP47921 (CSS box 30,0,1250,936.703125 at device scale 2) from a capture fetched 2026-12-07T18:25:29Z, capture SHA-256 3f2d8b5ce1c334f391175f0dd8bf3cf6f8badbff3c8bc18ce57722617cab39b9 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/crops/S6.png` | `c74a2602b0a74fc79bbc143d0d762d22ee1b415881f68c1e60414d0962ee4064` | crop of the foundation's grant page INV-107181 (CSS box 30,0,1250,898.3125 at device scale 2) from a capture fetched 2026-12-07T18:25:18Z, capture SHA-256 741a757f11bfff090469a0be9ebeaabd7d4fc0895fafabf954f25809c4ce3b56 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/marks.json` | `9e413119cd3a2c878a1708d36c9f2aaf8edab223292634fb7730cdd8ab3474d0` | the underline boxes on each crop, placed from the rectangles of the marked words that the page itself reported |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/pages.tsv` | `a105c326faaa8401e807bb9576910756258f0a6078a8b38ecf03c957d38eea9d` | for each crop: the page address, the time it was fetched and saved, the browser, the SHA-256 and size of the capture, the crop box and the crop's SHA-256 |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/record_as_drawn.tsv` | `6908c1ba85b00077b7b082837736a19d5d0af16ae65ead27ae7107c1cf188e65` | the record the builder draws every text from (the figure's rows of its original record; text as printed) |
| `posted/GQ1-six-grants-in-the-foundations-own-words/input/six.json` | `4c77cb4927b60513a69eca9294c7063c6c29f51d010b619d77657159f6858488` | the six grants in figure order and the words underlined (the author's selection) |

`posted/common/committed_media.py` joins the two tables of `data/committed/` on the exact listed grantee name. The builder draws every text from `input/record_as_drawn.tsv`; `record.tsv` binds each number in it to `facts.tsv`.

## Commands

```sh
python3 -I reproduce_posted.py --verify-files --figure GQ1
python3 -I reproduce_posted.py --figure GQ1
python3 -I reproduce_posted.py --figure GQ1 --self-test
```

The second command recounts the figure from `data/committed/` (`derive.py`), writes its page without a browser (`build/build.py --page-only`) and compares, as listed below. Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED` (exit 1). The third adds a dollar to one counted grant in a copy of `data/committed/` and must end `NOT REPRODUCED`. Python 3.10 or newer; the standard library only, and Pillow, which draws the underlines on the crops.

The same steps by hand:

```sh
python3 -I -B posted/GQ1-six-grants-in-the-foundations-own-words/derive.py --out out/by-hand/gq1
cmp out/by-hand/gq1/facts.tsv posted/GQ1-six-grants-in-the-foundations-own-words/facts.tsv && cmp out/by-hand/gq1/rows.tsv posted/GQ1-six-grants-in-the-foundations-own-words/rows.tsv
python3 -I -B posted/GQ1-six-grants-in-the-foundations-own-words/build/build.py --out out/by-hand/gq1/page --page-only
sha256sum out/by-hand/gq1/page/*.html   # compare with posted/GQ1-six-grants-in-the-foundations-own-words/expected/page.sha256
```

To render the picture as well, use a Python with Playwright for Python and its Chromium, and Pillow:

```sh
python3 -I reproduce_posted.py --figure GQ1 --render
```

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `0e94a1ad89702c0d96e00ba37afa3aa4b792e1dcbff7e53cecbeb0924cb34d34` |
| `rows.tsv` (from `derive.py`) | `8ede0ba6535c3930f3d90878eeb68c8a89a8a9f21cb3bd05ffd897a985d34674` |
| `figure.html` (from `build.py --page-only`) | `9c62d124fa67afd544b6daabbd373ee04201dba026357f2ad939f22e3003eeff` |
| `S1/crop_marked_all.png` (pixels, RGB) | `bb2954cdd48a952cebe42ebbedc60729a7690b2083580ad42f45accc5cd67e69` |
| `S2/crop_marked_all.png` (pixels, RGB) | `235907144757866e4403029aff62c83ea24964eb2c5adabe1e512872d7346bba` |
| `S3/crop_marked_all.png` (pixels, RGB) | `609bc7d6e0a2e880ce3b59b5e20da916ae1709711c5d63290c6dc18a1b2dc9ff` |
| `S4/crop_marked_all.png` (pixels, RGB) | `72225e46e666a3b3943cb4e16f3aa308552313096e555c38fc5d283a402ca1f8` |
| `S5/crop_marked_all.png` (pixels, RGB) | `41b7e5b42df0ba4bd802fc4594923eac4319fbbde2d75faa1ac702a246b066b5` |
| `S6/crop_marked_all.png` (pixels, RGB) | `850328e76a78b45e9bdd5fa84bd41cd81d5b1c93a878ae7da102a712f0a2bd5d` |

`facts.tsv` holds 52 facts: every number and name the figure states, with how it is counted. `rows.tsv` holds the 6 grant rows the figure counts.

## Levels

1. Tables: `facts.tsv`, `rows.tsv` are recounted byte for byte from `data/committed/`. Reached.
2. Record: every number printed on the picture is bound to a fact, and every element of the page has the text `record.tsv` gives. Reached.
3. Page: the page is byte-identical to `expected/page.sha256`, and the six crops with their underlines are pixel-identical to `expected/crops.tsv` (the crops were byte-identical to the ones the figure was made from). The page differs from the one the posted picture was rendered from in two ways only: it embeds the repository's fonts, where that page named the system's, and it refers to the crops beside it. Reached.
4. Picture: the picture was rendered from this page by Playwright for Python 1.62.0 with its Chrome Headless Shell 151.0.7922.34. That browser could not be run for this tree. This tree was rendered with Google Chrome 158.0.8127.88 through the same Playwright: `figure.png` came out byte-identical to the posted file (`expected/render_check.tsv`; seen side by side by the model that built this tree, not by a person). Reached with that browser: pixel-identical.

## Checking every element of the picture

`record.tsv` has one row per element: its id on the page (`data-el`), its kind, its text as printed, the facts it states (`key|format`, checked by `posted/common/record_check.py`: the fact's value in that format must appear in the text), any number of fixed wording with its source, and where in this repository it comes from. Rows of kind `mark` describe drawn shapes (bars, segments, markers, ribbons, flows, underlines) with the facts their sizes come from; rows of kind `input` bind the numbers the builder reads from `input/record_as_drawn.tsv` to `facts.tsv`. To check an element by hand, find its row, look up each cited key in `facts.tsv`, and follow the key's `how` column to the rows of `data/committed/` (`rows.tsv` lists them).

## The quoted purposes

`quotes.tsv` holds the 6 purposes the figure quotes, exactly as it prints them, with the grant id and the words underlined. The purpose column of the list is not published in this repository, so these are the only purposes here. To compare them with the foundation's list, obtain its download from the address in `data/committed/SOURCE.tsv` (`https://www.gatesfoundation.org/about/committed-grants/download`); the copy the figures used has SHA-256 `e44ef7ff098a9e9908b8062e70383f656459ab97b1ba8e3688544ffa1a07da6c`, and a later download can differ. Then:

```sh
python3 -I -B posted/common/check_quotes.py <the download> posted/GQ1-six-grants-in-the-foundations-own-words/quotes.tsv
```

The last line is `QUOTES MATCH` or `QUOTES DIFFER`. The builder of this tree ran it on the saved copy named in `SOURCE.tsv` and it ended `QUOTES MATCH`.

## The six pages

`input/pages.tsv` gives, for each crop, the page address, when it was fetched, the browser, the SHA-256 and size of the capture it was cut from, the box cut (CSS pixels at the device scale given) and the SHA-256 of the crop. The captures themselves are not published. The foundation's pages can change: a page fetched later can differ from the crop.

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
- the combined figure only is built (the six single-page figures were not posted);
- the crops are read from `input/crops/` and the underline boxes from `input/marks.json`, in place of the saved pages, which are not published;
- the page embeds the repository's fonts (Inter and Noto Serif, the families it names) in place of the system's; the crops are referenced as `S<n>/` beside the page in place of `../S<n>/`;
- the record it draws from is `input/record_as_drawn.tsv`: the rows the combined figure reads from the original record, columns id and value; the elements table names each page's address in place of a saved-page folder.

## Not checked

No person checked the figure or its tables. The counts were recounted by script from the published tables; the classification of grantees is the author's, by my count, as described in [METHOD.md](../../METHOD.md).
