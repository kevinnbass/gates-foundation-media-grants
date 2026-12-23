# Reproduce GR5: the 53 media organisations with grants the Gates Foundation's list files under "U.S. Program"

The picture is `figure.png` in this folder. These are directions: run every command from the repository root, with this folder at
`figures/GR5-us-program-roster/`. No step needs the network. Each command writes into a new folder under `out/` (the repository's
`.gitignore` leaves `out/` out); `check_entry.py` refuses a folder that exists; `derive.py` and `build/build.py` refuse one that is not
empty. None of them removes anything.

## What the figure counts

Every media organisation (a listed grantee name classed, by my count, as a news outlet, a journalism organisation or another media
producer, under the organisation name the classification groups it under) with a grant that the foundation's list of committed grants
files under its division "U.S. Program": the dollars filed under that division and the number of such grants, largest first. A grant
the list files under several divisions has its dollars divided equally among them, in exact fractions, and is counted once.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/grantee_classification.tsv` | `db3d7c0a5f8750a64141f26c26cf2cec4cf47019cf87be800065cad0f8181ca3` | the class of every listed grantee name, by my count, with the organisation it is grouped under |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and heading line (`derive.py` reads the heading line) |
| `fonts/Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | a font file the page embeds |
| `fonts/Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` | a font file the page embeds |
| `fonts/Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | a font file the page embeds |
| `fonts/Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` | a font file the page embeds |
| `fonts/NotoSerif-Bold.ttf` | `0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe` | a font file the page embeds |

## Tables: which are csv-quoted and which are plain

- The three tables of `data/committed/` are tab-separated with standard csv quoting. `derive.py` and `check_entry.py` read them so, in
  Python `csv.DictReader(f, delimiter='\t')`.
- Every table in this folder (`grants.tsv`, `rows.tsv`, `divisions.tsv`, `facts.tsv`, `record.tsv`, `elements.tsv`, `claims.tsv`,
  `sources.tsv`, `MANIFEST.tsv`) is plain tab-separated text: no cell is quoted, and a quotation mark is part of its cell (the texts that
  name a division print it between quotation marks). Read them with quoting off, in Python `csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)`.

## 1. The checks (standard library, Python 3.10 or newer)

```sh
python3 -I -B figures/GR5-us-program-roster/check_entry.py --out out/gr5-check
```

It prints:

```text
tables: grants.tsv, rows.tsv, divisions.tsv, facts.tsv and record.tsv rebuilt from data/committed/: the same bytes as this folder's
page: figure.html has the sha256 in expected/page.sha256
elements: 223 elements in elements.tsv, each the text of its row of record.tsv
as drawn: 53 names, 53 class marks, 53 grant counts, 53 amounts and 53 bars on the page equal this script's own count from data/committed/, and so do the title's three numbers and the legend's three counts
sentences: 76 tests of the sentences of the figure, claims.tsv and LIMITS.md, among them every sentence there that contains every, everything, only, none, most, largest, first, all, each or last tested against the count, and every row of claims.tsv read at rows.tsv and the page: all true
claims: 47 of 47 rows of claims.tsv (claim, kind and rests_on) written again from the count, word for word
REPRODUCED
```

The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1). `CHECKS.md` says what each line compares.

## 2. The self-test

```sh
python3 -I -B figures/GR5-us-program-roster/check_entry.py --out out/gr5-self-test --self-test
```

It makes the six checks above, then plants thirteen faults, each in a copy, and requires the check named to refuse the copy. A fault counts
as caught only when that check ran and reported it. With every fault caught it ends with exit 1 and NOT REPRODUCED, since the copies do
not reproduce (as the self-tests of the repository's `reproduce.py` and of `figures/gates-whole-list` end; those of
`figures/GR1-grants-running` and `figures/GR6-who-joined-when` end REPRODUCED); a fault not caught ends SELF-TEST FAILED, exit 3. After the six lines of part 1
it prints:

```text
self-test: one EdSurge grant (OPP1157475) raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: the drawn amount of EdSurge reads $7,022,358 against $6,022,358: the changed copy is caught by check (1)
self-test: a name changed (Education Week drawn as Education Weekly): refused by check (4): place 1: name drawn 'Education Weekly', the classification groups the grants under 'Education Week'
self-test: a class mark changed (EdSource drawn with the journalism organisation mark): refused by check (4): place 2 EdSource: class mark drawn Journalism organisation, bar colour News outlet; classed News outlet
self-test: an amount changed (EdSurge drawn as $6,022,359): refused by check (4): place 3 EdSurge: drawn '$6,022,359', counted $6,022,358 ($6,022,358.00)
self-test: a bar drawn 10% short (The 74): refused by check (4): place 4 The 74: bar 142.43 CSS px, on the scale 158.26
self-test: two rows swapped (places 2 and 3 drawn in each other's order): refused by check (5): largest first is not true of the rows as drawn
self-test: a sentence with "every" and no test added to a copy of LIMITS.md: refused by check (5): LIMITS.md: a sentence with no test: 'Every organisation drawn is a news outlet.'
self-test: NPR's place changed from 15th to 14th in a copy of claims.tsv: refused by check (5) and check (6) as a place: claims.tsv 21: a place: NPR said 14th, rows.tsv place 15
self-test: the names drawn that are not the name the list prints counted as 36 in a copy of LIMITS.md: refused by check (5): LIMITS.md: the sentence names37 is not there as the count writes it: '37 of the 53 names drawn are not the name the list prints for the grantee.'
self-test: the dollars counted under the other division changed by 50 cents in a copy of LIMITS.md: refused by check (5): LIMITS.md: the sentence listtotal is not there as the count writes it: 'The 144 grants come to $72,909,330.00 on the list; $7,463,134.50 of that is counted unde
self-test: NPR's dollars changed from $1,291,000 to $1,291,001 in a copy of claims.tsv: refused by check (5) and check (6) as a number: claims.tsv 21: a number: $1,291,001 said for NPR, rows.tsv $1,291,000
self-test: a name changed (Solutions Journalism Network written Solutions Journalism Networks) in a copy of claims.tsv: refused by check (5) and check (6) as a name: claims.tsv 30: a name: 'Solutions Journalism Networks' is not a name drawn on the roster
self-test: a class changed (the three called news outlets, not journalism organisations) in a copy of claims.tsv: refused by check (5) and check (6) as a class: claims.tsv 33: a class: Solutions Journalism Network said news outlet, rows.tsv journalism organisation
NOT REPRODUCED
```

## 3. The tables and the page alone

```sh
python3 -I -B figures/GR5-us-program-roster/derive.py --out out/gr5-derive
python3 -I -B figures/GR5-us-program-roster/build/build.py --out out/gr5-page --page-only
```

They print:

```text
derived: 144 grants, 53 organisations, 9 divisions, 19 facts, 223 record rows
page written: gr5-page/figure.html
```

`derive.py` writes `grants.tsv`, `rows.tsv`, `divisions.tsv`, `facts.tsv` and `record.tsv`; `build/build.py --page-only` writes
`figure.html`, the page with the repository's fonts embedded. Both are what `check_entry.py` compares (checks 1 and 2).

## 4. The picture, and the build it was made with

The picture's bytes were made with Playwright for Python 1.62.0 and its own browser, Chrome Headless Shell 151.0.7922.34, on Linux
x86_64: they are that browser's screenshot of the page. Rendered again with that build from this folder (the first two commands below,
with POSTED_CHROMIUM naming that build's executable), the picture is figure.png byte for byte: the run printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`.
The page it was rendered from is the page `build/build.py` writes, byte for byte (`CHECKS.md`).

The render needs Playwright for Python and Pillow in the Python that runs it: the commands run with `-I`, which leaves out packages
installed for the user alone (`pip install --user`), so set `PYTHON` to a Python that has them installed for itself. `POSTED_CHROMIUM`
names the browser; left unset, Playwright's own Chromium is used. The browser needs a home folder it can write to, and a short `TMPDIR`
(it refuses a long socket path). With another build, here Google Chrome 158.0.8127.88:

```sh
POSTED_CHROMIUM="$(command -v google-chrome)" "${PYTHON:-python3}" -I -B figures/GR5-us-program-roster/build/build.py --out out/gr5-render
"${PYTHON:-python3}" -I -B figures/GR5-us-program-roster/build/build.py --compare out/gr5-render/figure.png figures/GR5-us-program-roster/figure.png
cmp out/gr5-render/elements.tsv figures/GR5-us-program-roster/elements.tsv && echo "elements.tsv: the same bytes"
(cd figures/GR5-us-program-roster && sha256sum -c SHA256SUMS)
```

They print:

```text
browser: 158.0.8127.88
rendered: figure.png 2625 x 3000; 223 text elements, none overlapping, none outside the margins, none clipped; elements.tsv written
byte-identical: no; mean difference per channel 8.361 of 255; grey correlation at 64 x 64 0.99378
elements.tsv: the same bytes
figure.png: OK
README.md: OK
```

This other build gives the page and every text element as drawn byte for byte, and a picture alike but not byte-equal: the browser draws
every glyph anew. The first line names the browser the reader's own render used. Besides `figure.png`, `build/build.py` writes
`figure_1200.png`, `figure_560.png`, `figure.html` and `elements.tsv` into the same folder. The last command checks this folder's own
`figure.png` and `README.md` against `SHA256SUMS`. When it renders, `build/build.py` fails with `FAIL: layout: ...` on a page that overflows, a text
outside the margins, two texts that overlap, a clipped text or an amount over its bar, and with `FAIL: embedded fonts not applied` when
the browser did not use the fonts in `fonts/`.

## How the rows are ordered

`derive.py` ranks the organisations by the dollars filed under "U.S. Program", largest first. Organisations with equal dollars are in
the order of the line on which the list first prints a grant of theirs; the list runs from the newest grant down (`rows.tsv`, column
first_line_on_the_list). Two groups are equal: The 19th and Institute for Nonprofit News ($350,000), and Mississippi Center for
Investigative Reporting, Kindling Group and Lapham's Quarterly ($100,000).

## Columns

- `grants.tsv` (the 144 grants filed under the division, in the list's order): `grant_id`, `date_committed`, `grantee_as_the_list_prints_it`,
  `organisation`, `class`, `amount_usd`, `division_as_the_list_prints_it`, `divisions_on_the_grant`, `usd_counted_under_us_program`
  (the amount divided by the number of divisions, exact), `line_on_the_list` (the line of `data/committed/grants_committed.tsv`, its
  header being line 1)
- `rows.tsv` (the 53 organisations, in the figure's order): `place`, `organisation` (as the classification names it), `name_as_drawn`
  (the same, a typographic apostrophe drawn straight), `class`, `grants_filed_under_us_program`, `usd_filed_under_us_program` (exact),
  `usd_as_drawn` (to the dollar, half up), `usd_on_the_whole_list` (every grant of the organisation, under any division; for two
  organisations it adds grants listed to a name that no grant of `grants.tsv` shows: TED, "Sapling Foundation", 2 grants, $4,155,412,
  and Cascade PBS (Crosscut), "Crosscut Public Media", 1 grant, $800,000; no number drawn or claimed rests on this column),
  `first_line_on_the_list`
- `divisions.tsv`: `place`, `division`, `usd_filed_under_it_to_the_cent` (every media grant, divided equally among its divisions, rounded
  to the cent)
- `facts.tsv`: `key`, `value`, `how`
- `record.tsv`: `id`, `kind`, `text`, `class` (the class a name's mark and bar are drawn in), `facts` (what the element rests on: keys
  of `facts.tsv`, a place of `rows.tsv`, or the tables and columns it rests on; empty for the fixed words of the kicker, the legend's
  head and the first foot); `kind` is one of kicker, title, subtitle, legend_head, legend, place, name, grants, amount,
  note, foot
- `elements.tsv`: `element_id`, `kind`, `text_as_drawn` (the text of every text element of the page, read from the browser's render,
  in the page's order; the page's style draws the kicker in capitals, and its text here is as the page gives it)
- `claims.tsv`: `n`, `from`, `claim`, `kind`, `rests_on`, `sentence_as_posted` (47 rows): every sentence of the two texts
  written to go with the picture that gives a number, a place in the order, a name or a class, or says every, only, first or last,
  restated plainly (`claim`), and the plain conclusions of the long text, restated and marked as the author's reading (7 rows);
  `from` says which text, the short text or the long text; `kind` is fact or the author's reading; `rests_on` names the rows of this
  folder's tables the row rests on; `sentence_as_posted` is the sentence restated, word for word and in the text's own spelling. The
  two texts are not in this folder.
- `sources.tsv`: `source_id`, `what`, `address`, `saved_utc`, `sha256`, `what_was_saved`

## What a difference means

- `tables: differ`: a table of `data/committed/` is not the one listed above, or a rule in `derive.py` changed; the line names the file
  and its first line that differs.
- `page: differs` while the tables are the same: `build/build.py` or a font file changed.
- `elements: differ`: an element of `elements.tsv` is not the text of its row of `record.tsv`, or the two list other ids or another
  order.
- `as drawn: differ`: the page draws a name, mark, count, amount or bar that this script's own count does not give.
- `sentences:` names a sentence: it has no test, it is not in `LIMITS.md` as the count writes it, or it is not true of the count.
- `claims: differ`: a row of `claims.tsv` is not the one the count writes; the line names the row, the column and the kind of the difference.
- `as drawn: not made: no page to read`, with the same for `sentences:` and `claims:`: `build/build.py --page-only` wrote no page, so
  the three checks that read it were not made; the run ends NOT REPRODUCED.
- Only the picture differs: the browser build differs (part 4).

## Files

| File | What it is for |
|---|---|
| `REPRODUCE.md` | these directions |
| `CHECKS.md` | what was compared with what, by which script, and what was compared before this folder was written |
| `LIMITS.md` | the notes and foot of the figure word for word, then the rules the tables were counted under |
| `MANIFEST.tsv` | path, sha256 and bytes of every other file of the folder |
| `SHA256SUMS` | the sha256 of the picture and of README.md, for `sha256sum -c` |
| `figure.png` | the picture (2625 x 3000) |
| `elements.tsv` | the text of every text element of the page, read from the browser's render (read by check_entry.py) |
| `record.tsv` | every text element as derive.py writes it, with the facts it rests on (read by build/build.py and check_entry.py) |
| `grants.tsv`, `rows.tsv`, `divisions.tsv`, `facts.tsv` | the tables derive.py writes (compared by check_entry.py) |
| `claims.tsv` | the sentences of the texts that go with the picture, restated, with the rows they rest on (read by check_entry.py) |
| `sources.tsv` | the sources: the foundation's list as saved, the repository's tables and fonts |
| `derive.py` | recounts every number and name from data/committed/ and writes the five tables |
| `build/build.py` | writes the page from record.tsv with the repository's fonts; renders the picture and elements.tsv; compares two pictures |
| `check_entry.py` | the checks of this folder a reader can repeat, and its self-test |
| `expected/page.sha256` | the sha256 of the page build/build.py writes (read by check_entry.py) |
