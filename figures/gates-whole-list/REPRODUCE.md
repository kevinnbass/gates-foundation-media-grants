# Reproduce: the Gates Foundation's whole list of committed grants, in two pictures

The pictures are `figure.png` and `figure_2.png` in this folder. These are directions: run every command from the repository root, with this folder at `figures/gates-whole-list/`. No step needs the network. Each command writes into a new folder under `out/` (the repository's `.gitignore` leaves `out/` out); `check_entry.py` refuses a folder that exists; `derive.py` and `build/build.py` refuse one that is not empty. None of them removes anything.

## Inputs

| File | SHA-256 | What it is |
|---|---|---|
| `data/committed/grants_committed.tsv` | `58bef8fc237911458e38b67f154ae2b5e72aa1aeca22cc32bcaa41a8ba182f6b` | every grant on the foundation's list of committed grants, purpose column omitted |
| `data/committed/SOURCE.tsv` | `972dec35e0e5112c1e09d3243b4937f7be176d178657ed43dd9fe042ea289248` | the saved download's address, size, SHA-256 and heading line (`derive.py` reads the heading line) |
| `figures/gates-whole-list/input/names_printed_apart.tsv` | `89add2da92ad23d5e7fe30f2b8b0906da67328b3380af1df0f3bcfea5acdd33f` | which names the list prints apart from each of the forty largest, with the ties the list prints between the two names |
| `figures/gates-whole-list/input/source_dates.tsv` | `69a35bf4d1034d4529e8bf2d0547429f845f83af9992906675a64ad57d57934d` | the date the download was saved |
| `fonts/` (Inter-Regular.otf, Inter-Medium.otf, Inter-SemiBold.otf, Inter-Bold.otf, NotoSerif-Bold.ttf) | the repository's | the fonts `build/build.py` embeds in the pages |

## Tables: which are csv-quoted and which are plain

- `data/committed/grants_committed.tsv` and `data/committed/SOURCE.tsv` are tab-separated with standard csv quoting: a cell with a quotation mark is quoted and its marks doubled (one grantee, `Persuaders LLC "(Product) RED"`). `derive.py` and `check_entry.py` read them so, for example in Python `csv.DictReader(f, delimiter='\t')`.
- `rows.tsv`, the table of every printed name, is written the same way, with csv quoting.
- Every other table in this folder (`record.tsv`, `elements.tsv`, `facts.tsv`, `claims.tsv`, `sources.tsv`, `input/*.tsv`, `MANIFEST.tsv`) is plain tab-separated text: no cell is quoted, and a quotation mark is part of its cell. The tile `"Updated 1 December, 2026"` (element `tile_upd_v`) begins and ends with one. Read them with quoting off, for example in Python `csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)`; a reader with csv quoting drops the marks of that cell.

## 1. The tables, the pages and the claims (standard library, Python 3.10 or newer)

```sh
python3 -I -B figures/gates-whole-list/check_entry.py --out out/whole-list-check
```

It prints:

```text
tables: facts.tsv, rows.tsv and record.tsv rebuilt from data/committed/ and input/: the same bytes as this folder's
pages: figure.html and figure_2.html have the sha256 in expected/page.sha256
elements: 542 elements in elements.tsv, each the text and mark value of its row of record.tsv
claims: 15 of 15 claims: every number and every listed name stands in the elements the claim names
whole dollars: 42796 of 42796 amounts on the list are whole dollars: no amount drawn to the dollar is rounded
ties: 48 of 48 lines of input/names_printed_apart.tsv show a tie the list prints between the two names
REPRODUCED
```

`derive.py` (which `check_entry.py` runs) writes `facts.tsv` (102 facts), `rows.tsv` (all 13,730 printed names, ranked) and `record.tsv` (542 elements and marks) into `out/whole-list-check/derive/`. To run it alone: `python3 -I -B figures/gates-whole-list/derive.py --out out/whole-list-derive`; it prints `derived: 102 facts, 542 record rows, 13730 printed names ranked in rows.tsv`.

## 2. The self-test

```sh
python3 -I -B figures/gates-whole-list/check_entry.py --out out/whole-list-self-test --self-test
```

It ends with exit 1 and prints:

```text
self-test: one GAVI Alliance grant raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: the drawn total of place 1 (r1_usd) reads $6,456,053,084 against $6,455,053,084: the changed copy is caught
self-test: a line with no tie added to a copy of input/names_printed_apart.tsv (line 50): refused by check (6)
NOT REPRODUCED
```

## 3. The pictures (needs Playwright for Python and Pillow)

Set `PYTHON` to a Python that has Playwright for Python and Pillow installed for that Python itself: the commands run with `-I`, which leaves out packages installed for the user alone (`pip install --user`). Set `POSTED_CHROMIUM` to a Chrome or Chromium executable, or leave it unset for Playwright's own Chromium.

```sh
"${PYTHON:-python3}" -I -B figures/gates-whole-list/build/build.py --out out/whole-list-render
cmp out/whole-list-render/elements.tsv figures/gates-whole-list/elements.tsv && echo "elements.tsv: the same bytes"
(cd out/whole-list-render && grep png ../../figures/gates-whole-list/SHA256SUMS | sha256sum -c -)
```

It prints:

```text
image 1: renderer 158.0.8127.88; measured {"free_above_foot": 9.6}
image 2: renderer 158.0.8127.88; measured {"free_above_foot": 15.7}
built: 542 elements
elements.tsv: the same bytes
figure.png: OK
figure_2.png: OK
```

Besides the two pictures, `build/build.py` writes into the same folder six smaller copies (figure_1600.png, figure_1200.png and figure_560.png, and the same three of figure_2), the two pages and `elements.tsv`. The two `image N:` lines name the browser the reader's own render used, and its measure of the room left above the foot; with another browser they name that one.

The pictures were made with Playwright for Python 1.62.0 driving Google Chrome 158.0.8127.88 and Pillow 12.3.0, on Linux. With that build the render gives these bytes. With another browser, Pillow or font configuration the pixels can differ, and the `sha256sum -c` line says FAILED; `elements.tsv` (every word and every mark's value as drawn) and the checks of part 1 still stand.

## How the ranking is ordered

`derive.py` ranks printed names by committed total, largest first; names with equal totals are ordered by name. 5,785 of the 13,730 names share a total with another name, so their places in `rows.tsv` are by name order. It ranks grants by amount, largest first; grants with equal amounts are ordered by grant id (places 10 and 11, and 21 and 22, of the 25 largest are such pairs). Place 41 of `rows.tsv` is not tied with place 40.

## Columns

- `record.tsv`: `id`, `image`, `kind`, `text`, `value`, `facts`
- `elements.tsv`: `element_id`, `image`, `kind`, `text_as_drawn`, `mark_value`, `facts`
- `facts.tsv`: `key`, `value`, `how`
- `rows.tsv`: `place`, `name_as_the_list_prints_it`, `committed_usd`, `grants`, `first_year`, `last_year`, `first_date`, `last_date`
- `claims.tsv`: `n`, `claim`, `elements`, `names`
- `sources.tsv`: `source_id`, `what`, `address`, `saved_utc`, `sha256`, `how_to_obtain`
- `input/source_dates.tsv`: `fact`, `value`, `how`
- In `record.tsv` and `elements.tsv`, `facts` says what an element rests on: keys of `facts.tsv` (`list.names`), a key prefix standing for every key that begins with it (`top40.1`, `band.4`), a formula of keys (`band.0.grants / list.grants`), a place of `rows.tsv`, or a table of `input/`; a mark (a bar) has no text (kind `mark`) and carries its value in `value` (record) and `mark_value` (elements); `kind` is one of amount, band, band_grants, band_names, band_usd, column_head, date, foot, grants_years, kicker, label, legend, mark, name, note, panel_head, place, running_share, share, source, subtitle, tile, tile_label, title.
- `input/names_printed_apart.tsv`, 19 columns, one line for each name the list prints apart from one of the forty largest (48 lines). `derive.py` reads three of them: `large_name_as_printed`, `other_name_as_printed` and `kind`; `check_entry.py` reads `one_name_holds_the_other` and the three columns after it. The columns:
  - `place_of_the_large_name`: the place of the large name among all printed names (1 to 40)
  - `large_name_as_printed`: the large name, as the list prints it (read by derive.py)
  - `its_committed_usd`: the large name's committed total
  - `other_name_as_printed`: the other name the list prints apart from it, as the list prints it (read by derive.py)
  - `kind`: one of three: "named as an office, school, centre or country unit under a name that begins as the large name does"; "a body and a foundation that carries its whole name, printed as two names"; "another name that carries part of its name, its initials or its website" (read by derive.py: a note sums only names of the first kind, and only where ten or more are)
  - `its_grants`: the other name's number of grants
  - `its_committed_usd_`: the other name's committed total (with a trailing underscore, to tell it from the large name's)
  - `its_first_date`: the other name's first date committed
  - `its_last_date`: the other name's last date committed
  - `its_city_as_printed`: the city the list prints for the other name
  - `its_country_as_printed`: the country the list prints for the other name
  - `itself_among_the_forty_at`: the other name's place where it is itself one of the forty, else empty
  - `its_place_among_all_names`: the other name's place among all printed names
  - `one_name_holds_the_other`: yes where one printed name stands whole inside the other, else no
  - `rare_words_of_the_name_in_common`: the longest runs of words the two names share, little words (of, the, for, and, Inc and the like) left out, kept when fewer than one in a thousand of the list's names carry the run
  - `initials_of_one_name_in_the_other`: the initials of one name where they stand as a word in the other (WHO, FHI), else no
  - `website_domain_in_common`: the registered domain of a website the list prints for both names (who.int), else no
  - `same_city_and_country`: yes where the list prints the same city and country for both; shown, and not counted as a tie
  - `how_it_is_counted`: how the table counts the two names: never added to each other

## What a difference means

- `tables: differ`: a table of `data/committed/` or of `input/` is not the one listed above, or a rule in `derive.py` changed; the line names the earliest line that differs.
- `pages: differ` while the tables are the same: `build/build.py` or a font file changed.
- `ties:` names lines: a line of `input/names_printed_apart.tsv` shows no tie the list prints.
- `FAIL: layout` from `build/build.py`: with this browser and these fonts a text overflows, leaves the picture, overlaps another or is clipped, or a size-band bar is not drawn at its set width; the line names the elements.
- `FAIL: embedded fonts not applied` from `build/build.py`: the browser did not use the fonts in `fonts/`.
- Only `sha256sum -c` fails: the browser or the image library differs.

## Files

| File | What it is for |
|---|---|
| `REPRODUCE.md` | these directions |
| `CHECKS.md` | what was compared with what, by which script, and what was compared before this folder was written |
| `LIMITS.md` | the limits of the two pictures: their feet word for word, then the rules the tables were counted under |
| `MANIFEST.tsv` | path, sha256 and bytes of every other file of the folder |
| `SHA256SUMS` | the sha256 of the two pictures and of README.md, for `sha256sum -c` |
| `figure.png` | picture 1: the whole list as one bar and the forty largest names (3000 x 4320) |
| `figure_2.png` | picture 2: every grant by size, and the 25 largest grants (3000 x 3372) |
| `elements.tsv` | every text element and mark of both pictures as the browser drew them (read by check_entry.py; the render must give the same bytes) |
| `record.tsv` | every text element and mark as written by derive.py, with the facts it rests on (read by build/build.py and check_entry.py) |
| `facts.tsv` | the totals, counts and amounts the pictures' numbers are made from (102 facts); shares are computed by derive.py from them and from data/committed/ and stand in record.tsv; the amounts in the notes are names' totals in rows.tsv, or facts here (written by derive.py; compared by check_entry.py) |
| `rows.tsv` | every printed name on the list, ranked by committed total (written by derive.py with csv quoting; compared by check_entry.py) |
| `claims.tsv` | the facts stated in the sentences that go with the pictures, each with the elements and names it rests on (read by check_entry.py) |
| `sources.tsv` | the sources: the foundation's list, the repository's tables, this folder's input/ |
| `derive.py` | recounts every number and name from data/committed/ and input/ and writes facts.tsv, rows.tsv, record.tsv |
| `build/build.py` | draws the two pages from record.tsv with the repository's fonts; renders the pictures and elements.tsv |
| `check_entry.py` | the checks of this folder a reader can repeat, and its self-test |
| `expected/page.sha256` | the sha256 of the two pages build/build.py writes (read by check_entry.py) |
| `input/names_printed_apart.tsv` | which names the list prints apart from each of the forty largest, with the ties the list prints between the two names (19 columns; derive.py reads three; check_entry.py tests the ties) |
| `input/source_dates.tsv` | the date the foundation's list was saved (read by derive.py) |
