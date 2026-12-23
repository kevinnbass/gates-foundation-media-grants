# Reproduce GR1: Media organisations with a Gates grant running, year by year

Directions. Run every command from the repository root. This folder is `figures/GR1-grants-running/`; it reads the repository's `data/committed/` and
`fonts/`. No step needs the network.

## What the figure counts

Every media grant (an exact listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media producer) is taken to run from the month of its date for its listed duration (column `months`); the 268 grants of the 36 rows are drawn as bars. An organisation has a grant running in a calendar year when any month of one of its grants falls in that year. The strip counts the organisations with a grant running each year; the rows are the organisations with a grant running in ten or more calendar years, longest first; red marks a grant listed to run into 2027 or later.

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
`rows.tsv`. `build/build.py` reads `input/tables/` (through `build/figfacts.py`) to place the bars; `first_grant_by_year.tsv` is not drawn: it is recounted and compared only.

## Commands

The two Python commands need Python 3.10 or newer and the standard library only; the third needs `sha256sum` (GNU coreutils).

```sh
python3 -I -B figures/GR1-grants-running/reproduce_figure.py --out out/gr1 --self-test
python3 -I -B figures/GR1-grants-running/build/check_claims.py
(cd figures/GR1-grants-running && sha256sum -c SHA256SUMS)
```

They print, among other lines:

```text
PASS | derive.py ran
PASS | facts.tsv recounted byte for byte
PASS | rows.tsv recounted byte for byte
PASS | record.tsv: every cited fact of its 561 rows equals the recount (0 differ)
PASS | record.tsv: every printed number is a cited fact or a fixed number (0 not)
PASS | page figure.html SHA-256 4003b115ad8000fc equals expected/page.sha256
PASS | elements.tsv equals the elements table held here
PASS | self-test 1 (one media grant listed 12 months longer in a copy of data/committed/ (the first, in grant_spans.tsv's order, whose organisation then has a grant running in one more calendar year up to 2029)): derive.py ran; 1 cited facts the figure prints differ
REPRODUCED
claims: PASS (12 claims)
figure.png: OK
README.md: OK
```

`reproduce_figure.py` recounts the four tables, `facts.tsv` and `rows.tsv` from `data/committed/` and compares them byte for byte;
checks that every fact `record.tsv` cites equals the recount, and that every number written in digits in a printed text is a cited
fact's value, a year in its key, a cited list's length, or a number of column `fixed` with its reason (numbers written as words are not
read); writes the page without a browser and compares its SHA-256 with `expected/page.sha256` and its elements with `elements.tsv`.
`--self-test` makes each planted fault the script lists in a copy of `data/committed/` and recounts from the copy: a fault counts as
caught only when the recount ran and a fact the figure prints changed. A caught fault gives a `PASS | self-test` line and the run still ends
`REPRODUCED`; the self-tests of the repository's `AGENTS.md` expect exit 1 and `NOT REPRODUCED` instead. The last line is
REPRODUCED (exit 0) or NOT REPRODUCED (exit 1); a stop in `derive.py`, and `--render` without Pillow, print a FAIL line and end NOT REPRODUCED.
The output folder must be new: if it exists the script says so and stops. `build/check_claims.py` checks the sentences of
`claims.tsv` against `facts.tsv` and `record.tsv`.

The page alone, as `reproduce_figure.py` writes it:

```sh
python3 -I -B figures/GR1-grants-running/build/build.py running --out out/gr1-page --page-only
```

It prints `page written: gr1-page/figure.html and elements.tsv` and writes `figure.html` and `elements.tsv` into `out/gr1-page/`.

## The picture, and the build it was made with

The picture's bytes were made with Playwright for Python 1.62.0 and its own browser, Chrome Headless Shell 151.0.7922.34, on Linux
x86_64. Rendered again with that build from this folder (the command below, with POSTED_CHROMIUM naming that build's executable), the
picture is figure.png byte for byte: the run printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`.
`reproduce_figure.py --render` renders the page and compares the picture with `figure.png`; it needs Playwright for Python and Pillow
in the Python that runs it (`python3 -I` leaves out the user's own site-packages, so install them into a virtual environment, not
with `pip install --user`), and a short `TMPDIR` (the browser refuses a long socket path). Without `POSTED_CHROMIUM` it uses
Playwright's own browser: with Playwright 1.62.0 that is the build above. With another build,
named by `POSTED_CHROMIUM`, for example a Google Chrome on your computer:

```sh
POSTED_CHROMIUM="$(command -v google-chrome)" python3 -I -B figures/GR1-grants-running/reproduce_figure.py --out out/gr1-render --render
```

a reader gets the tables, `facts.tsv`, `rows.tsv`, the page and the elements table byte for byte, and a picture alike but not
byte-equal. The command prints, among other lines:

```text
PASS | page figure.html SHA-256 4003b115ad8000fc equals expected/page.sha256
PASS | elements.tsv equals the elements table held here
PASS | build.py rendered the picture
PASS | rendered picture: grey correlation at 64 x 64 with figure.png at least 0.99
REPRODUCED
```

and a line `byte-identical: no; ...` with the mean difference and the correlation. The correlation is coarse: it would not catch a
changed number; those are caught by the tables, the record and the page.

## Expected outputs

| File | SHA-256 |
|---|---|
| `facts.tsv` (from `derive.py`) | `68c6d5e46c81090a4661e88e4f95cb52495cd7d01049730be64b39fc9b214caa` |
| `rows.tsv` (from `derive.py`) | `2e229dedea1393f2334d21254feb483e53c3a60a77a9c09d38e12c5c03e87df6` |
| `figure.html` (from `build.py --page-only`) | `4003b115ad8000fc899ed034b155ea0043391e6b72a73edd72a735b617eb3cd4` |

## Tables

Every table here is tab-separated. The tables `derive.py` writes (`input/tables/`, `rows.tsv`, `facts.tsv`) use standard csv quoting;
only `facts.tsv` has quoted cells today. `record.tsv` and `elements.tsv` are plain: read them with quoting off. `claims.tsv` and
`sources.tsv` are plain too and hold no quotation mark, so both readings give the same cells.

## Files

- `REPRODUCE.md`: these directions.
- `CHECKS.md`: what was compared with what, by script, and the result.
- `LIMITS.md`: the limits printed on the figure, the limits said here, and what the figure does not show.
- `WORDING.md`: the fixed words of this figure, which record.tsv cites.
- `MANIFEST.tsv`: every file of this folder with its sha256 and bytes.
- `SHA256SUMS`: the sha256 of the picture and of README.md, in the form `sha256sum -c` reads.
- `figure.png`: the picture, GR1, as built with the build named above (sha256 in SHA256SUMS and MANIFEST.tsv).
- `elements.tsv`: the text of every element of the page (561 rows: element id, kind, text, record id, source).
- `record.tsv`: every element of the picture (561 rows): id, kind, text as printed, the facts it states (column fields), fixed numbers with their reason, source, and column `source_words`: the words of the
  source the row was taken from, as written when the figure was made (for a bar, its row of `input/tables/grant_spans.tsv`, cells
  joined by ` | `); no script reads it, and 13 of its cells are found in no other file here.
- `facts.tsv`: the facts the figure and the sentences of claims.tsv state, with other facts of the same tables that nothing here cites (listed below); 653 rows: key, value, how it is counted (written by derive.py).
- `rows.tsv`: the 524 media grant rows the tables are counted from (written by derive.py).
- `claims.tsv`: the factual sentences said of the figure (12), restated plainly, each with the facts it rests on (column rests_on_facts) and the numbers that rest on a stated reason (column fixed).
- `sources.tsv`: every source: address, the version read, sha256, bytes, and where it is.
- `derive.py`: recounts the four tables, facts.tsv and rows.tsv from the repository's data/committed/.
- `reproduce_figure.py`: rebuilds and compares the tables, the record, the page and the elements table, and with --render the picture (commands above).
- `build/build.py`: writes the page (HTML, the repository's fonts embedded) and elements.tsv from record.tsv, and with no --page-only renders the picture.
- `build/figfacts.py`: the facts the figure prints, derived from the four tables (used by derive.py, reproduce_figure.py and build.py).
- `build/check_claims.py`: checks claims.tsv against facts.tsv and record.tsv.
- `expected/page.sha256`: the SHA-256 of the page build.py writes.
- `expected/figure-without-fonts.html`: that page with each embedded font's data replaced by the font file's name, to read and to compare by eye.
- `input/tables/grant_spans.tsv`: one row per media grant: organisation, class, the first and last month of its listed term, dollars.
- `input/tables/running_by_year.tsv`: one row per year, 1997 to 2030 (34 rows): grants and organisations with a grant running, by class.
- `input/tables/org_timeline.tsv`: one row per organisation: grants, dollars, first and last grant year, calendar years with a grant running, last listed month.
- `input/tables/first_grant_by_year.tsv`: one row per organisation under the year of its first grant.

Facts in `facts.tsv` that no row of `record.tsv` and no sentence of `claims.tsv` cites (299), by key (they describe the tables the figure is drawn from): `grants` 1; `lowest_2016_2026` 1; `media.*` 3; `n_grants_drawn` 1; `n_grants_drawn_into27` 1; `peak_unique` 1; `running` 1; `running_news` 34; `spans` 256.

## What a difference means

- `derive.py` output differs: a table of `data/committed/` is not the one this folder was made from, or the rule changed.
- The page differs while the tables match: `build/build.py`, `record.tsv` or a font file changed (compare
  `expected/figure-without-fonts.html` with the new page after the same replacement of the font data).
- A record check fails: a printed number is not the fact it cites, or a number on the picture has no source.
- Only the picture differs: the browser build differs (see above).

## Not checked

No person checked the figure or its tables (what was compared with what, by script: `CHECKS.md`). The classification of grantees is
the author's, by my count, as described in [METHOD.md](../../METHOD.md).
