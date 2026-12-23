# Reproduce GR6: Every media organisation under the year of its first Gates grant

Directions. Run every command from the repository root. This folder is `figures/GR6-who-joined-when/`; it reads the repository's `data/committed/` and
`fonts/`. No step needs the network.

## What the figure counts

Every media organisation (an exact listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media producer, grouped under the organisation it belongs to) under the year of its earliest media grant on the list, largest total committed first within each year. Red marks a first grant dated 2025 or 2026.

A grant on the list is a commitment, a promise that can be paid over several years: the list does not show what was paid. A grant
record shows money and its stated purpose, not what an organisation published. Which grantees are media organisations, and their
classes, are by my count.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `fonts/Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | a font file the page embeds |
| `fonts/Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` | a font file the page embeds |
| `fonts/Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | a font file the page embeds |
| `fonts/Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` | a font file the page embeds |
| `fonts/NotoSerif-Bold.ttf` | `0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe` | a font file the page embeds |

`derive.py` joins the two tables of `data/committed/` on the exact listed grantee name and writes the four tables, `facts.tsv` and
`rows.tsv`. `build/build.py` draws every text from `record.tsv` and reads no table. `running_by_year.tsv` feeds no fact of this figure; it is recounted and compared here only. From `org_timeline.tsv` the figure takes one fact, the number of organisations (184, its row count); from `grant_spans.tsv` one, the month of the latest media grant (`claims.tsv` only); every other fact comes from `first_grant_by_year.tsv`.

## Commands

The two Python commands need Python 3.10 or newer and the standard library only; the third needs `sha256sum` (GNU coreutils).

```sh
python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out out/gr6 --self-test
python3 -I -B figures/GR6-who-joined-when/build/check_claims.py
(cd figures/GR6-who-joined-when && sha256sum -c SHA256SUMS)
```

They print, among other lines:

```text
PASS | derive.py ran
PASS | facts.tsv recounted byte for byte
PASS | rows.tsv recounted byte for byte
PASS | record.tsv: every cited fact of its 262 rows equals the recount (0 differ)
PASS | record.tsv: every printed number is a cited fact or a fixed number (0 not)
PASS | page figure.html SHA-256 52c948aeb7579395 equals expected/page.sha256
PASS | elements.tsv equals the elements table held here
PASS | self-test 1 (one organisation's first media grant dated one year earlier in a copy of data/committed/ (the first organisation, in grant_spans.tsv's order, whose first grant is dated after 1997)): derive.py ran; 16 cited facts the figure prints differ
REPRODUCED
claims: PASS (22 claims)
figure.png: OK
README.md: OK
```

`reproduce_figure.py` recounts the four tables, `facts.tsv` and `rows.tsv` from `data/committed/` and compares them byte for byte;
binds every fact `record.tsv` cites to the recount and every number printed on the figure to a fact (or to column `fixed`, with its
reason); writes the page without a browser and compares its SHA-256 with `expected/page.sha256` and its elements with `elements.tsv`.
`--self-test` makes each planted fault the script lists in a copy of `data/committed/` and recounts from the copy: a fault counts as
caught only when the recount ran and a fact the figure prints changed. This command also rebuilds and compares the figure, so with
`--self-test` it ends `REPRODUCED` when every planted fault is caught (the repository's own
`reproduce.py --self-test` commands end NOT REPRODUCED: they only recount the copy with the fault).
The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1).
The output folder must be new: if it exists the script says so and stops. `build/check_claims.py` checks the sentences of
`claims.tsv` against `facts.tsv` and `record.tsv`.

The page alone, as `reproduce_figure.py` writes it:

```sh
python3 -I -B figures/GR6-who-joined-when/build/build.py joined --out out/gr6-page --page-only
```

It prints `page written: gr6-page/figure.html and elements.tsv` and writes `figure.html` and `elements.tsv` into `out/gr6-page/`.

## The picture, and the build it was made with

The picture's bytes were made with Playwright for Python 1.62.0 and its own browser, Chrome Headless Shell 151.0.7922.34, on Linux
x86_64. Rendered again with that build from this folder (the command below, with POSTED_CHROMIUM naming that build's executable), the
picture is figure.png byte for byte: the run printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`.
`reproduce_figure.py --render` renders the page and compares the picture with `figure.png`; it needs Playwright for Python and Pillow
in the Python that runs it (`python3 -I` leaves out the user's own site-packages, so install them into a virtual environment, not
with `pip install --user`), and a short `TMPDIR` (the browser refuses a long socket path). Without `POSTED_CHROMIUM` it uses
Playwright's own browser: with Playwright 1.62.0 that is the build above. With another build,
named by `POSTED_CHROMIUM`, for example a Google Chrome on the reader's machine:

```sh
POSTED_CHROMIUM="$(command -v google-chrome)" python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out out/gr6-render --render
```

a reader gets the tables, `facts.tsv`, `rows.tsv`, the page and the elements table byte for byte, and a picture alike but not
byte-equal. The command prints, among other lines:

```text
PASS | page figure.html SHA-256 52c948aeb7579395 equals expected/page.sha256
PASS | elements.tsv equals the elements table held here
PASS | build.py rendered the picture
PASS | rendered picture: grey correlation at 64 x 64 with figure.png at least 0.99
REPRODUCED
```

and a line `byte-identical: no; ...` with the mean difference and the correlation. Small changes are caught by the tables, the
record and the page, not by the picture.

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `2ed526ce1e6938c309e11e8af29140b1a0d493170acc43b8bf3abc3fa410a8e2` |
| `rows.tsv` (from `derive.py`) | `2e229dedea1393f2334d21254feb483e53c3a60a77a9c09d38e12c5c03e87df6` |
| `figure.html` (from `build/build.py joined --out <folder> --page-only`) | `52c948aeb757939577feb47a40b5c879387fafee7e573cdd999fad79ebc86647` |

## Tables

Every table here is tab-separated. `facts.tsv`, `rows.tsv` and the four tables under `input/tables/` are written by `derive.py` with
standard csv quoting; today only `facts.tsv` holds a quoted cell. `record.tsv`, `elements.tsv`, `claims.tsv` and `sources.tsv` are
plain tab-separated text.

## Files

- `REPRODUCE.md`: these directions.
- `CHECKS.md`: what was compared with what, by script, and the result.
- `LIMITS.md`: the limits printed on the figure, the limits said here, and what the figure does not show.
- `WORDING.md`: the fixed words of this figure, which record.tsv cites.
- `MANIFEST.tsv`: every other file of this folder with its sha256 and bytes.
- `SHA256SUMS`: the sha256 of the picture and of README.md, in the form `sha256sum -c` reads.
- `figure.png`: the picture, GR6, as built with the build named above (sha256 in SHA256SUMS and MANIFEST.tsv).
- `elements.tsv`: the text of every element of the page (262 rows: element id, kind, text, record id, source).
- `record.tsv`: every element of the picture (262 rows): id, kind, text as printed, the facts it states (column fields), fixed numbers with their reason, source, and source_words (the words or value of the source the text rests on).
- `facts.tsv`: every fact the figure and the sentences of claims.tsv state (208 rows): key, value, how it is counted (written by derive.py).
- `rows.tsv`: the 524 media grant rows the tables are counted from (written by derive.py).
- `claims.tsv`: the factual sentences said of the figure (22), restated plainly, each with the facts it rests on; column from: whether the sentence is from the short text or the long text said of the figure.
- `sources.tsv`: every source: address, the version read, sha256, bytes, and where it is.
- `derive.py`: recounts the four tables, facts.tsv and rows.tsv from the repository's data/committed/.
- `reproduce_figure.py`: rebuilds and compares the tables, the record, the page and the elements table, and with --render the picture (commands above).
- `build/build.py`: writes the page (HTML, the repository's fonts embedded) and elements.tsv from record.tsv, and with no --page-only renders the picture.
- `build/figfacts.py`: the facts the figure prints, derived from the four tables (used by derive.py and reproduce_figure.py).
- `build/check_claims.py`: checks claims.tsv against facts.tsv and record.tsv.
- `expected/page.sha256`: the SHA-256 of the page build.py writes.
- `expected/figure-without-fonts.html`: that page with each embedded font's data replaced by the font file's name, to read and to compare by eye.
- `input/tables/grant_spans.tsv`: one row per media grant: organisation, class, the first and last month of its listed term, dollars.
- `input/tables/running_by_year.tsv`: one row per year, 1997 to 2030 (34 rows): grants and organisations with a grant running, by class.
- `input/tables/org_timeline.tsv`: one row per organisation: grants, dollars, first and last grant year, calendar years with a grant running, last listed month.
- `input/tables/first_grant_by_year.tsv`: one row per organisation under the year of its first grant.

Facts in `facts.tsv` that no row of `record.tsv` and no sentence of `claims.tsv` cites, by key (they describe the tables the figure is drawn from): `first_2025_26` 1; `media.*` 3.

## What a difference means

- `derive.py` output differs: a table of `data/committed/` is not the one this folder was made from, or the rule changed.
- The page differs while the tables match: `build/build.py`, `record.tsv` or a font file changed (compare
  `expected/figure-without-fonts.html` with the new page after the same replacement of the font data).
- A record check fails: a printed number is not the fact it cites, or a number on the picture has no source.
- Only the picture differs: the browser build differs (see above).

## Not checked

No person checked the figure or its tables (what was compared with what, by script: `CHECKS.md`). The classification of grantees is
the author's, by my count, as described in [METHOD.md](../../METHOD.md).
