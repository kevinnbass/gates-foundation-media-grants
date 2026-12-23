# Rebuild the figures from this repository

Run the commands from the repository root. Use Python 3.10 or newer.
All build outputs go into new folders under `out/`.

## 1. Check the supplied files

```sh
python3 -I reproduce.py --verify-files
```

The manifest covers all three figures. Each listed file must pass. The command
exits with status 1 if a file is missing or has a different SHA-256.

## 2. Rebuild and compare

```sh
python3 -I reproduce.py
python3 -I reproduce.py --figure committed
python3 -I reproduce.py --figure paid-2015-2024
python3 -I reproduce.py --figure all
```

The commands select the eight-year paid figure, the committed figure, the
ten-year paid figure and all three figures. All mode emits one verdict. For each
figure the command joins grants to classifications and compares its tables,
HTML and text, numbers and geometry ledgers against `expected/` and its
`committed/` and `paid_2015_2024/` subfolders. The ten-year rebuild applies
the employee matching gift rule and compares the excluded rows. The counts, dollars, names and printed text must match exactly.
Geometry can differ by up to 0.01 CSS pixels. It reruns the figure checker's
16 checks and their controls. The last line is `REPRODUCED` on exit 0
or `NOT REPRODUCED` on exit 1.

```sh
python3 -I reproduce.py --self-test
python3 -I reproduce.py --figure committed --self-test
python3 -I reproduce.py --figure paid-2015-2024 --self-test
```

Each command adds a dollar to one counted grant in a copy of the input.
Expect exit 1 and `NOT REPRODUCED`.

## 3. Render the PNG with Chromium (optional)

Use a Python virtual environment with Playwright for Python and its
Chromium browser. For a new environment, activate it first and use its
Python for the commands below. Setup can download packages. These commands
were not run by the builder.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 -I reproduce.py --render
python3 -I reproduce.py --figure committed --render
python3 -I reproduce.py --figure paid-2015-2024 --render
```

Each render command reruns Level 2 for its figure. It renders the new HTML
at 1600 CSS pixels with device scale 2, using a full page screenshot after the
fonts load. The PNG is in the new run's `figure/` folder. The command
reports whether its file bytes match the supplied PNG. Different Chromium
versions can produce different pixels. Level 2 decides the verdict.

## 4. Rebuild from the original source files (optional)

### Paid grants from the IRS XML files

This command needs the network and was not run by the builder.

```sh
python3 -I src/returns_fetch_and_parse.py --fetch
```

It downloads the 10 public IRS XML files listed in
`data/returns.tsv` into the new output folder. Every row of every year is
read from its return. The parser writes `parsed_grants.tsv` and
`comparable_grants.tsv`, the latter with the published columns. It checks
the EIN, filing period, grant count, amount and filed total line, and
compares each row in filing order. Every column should match the
ten-year master. Its 2017 to 2024 rows are the corrected
eight-year input, in the same order.

For saved copies, pass `--xml YEAR FILE` once per return. The builder ran
this local mode on all 10 saved returns. Use it to
check any subset.

### Committed grants from the foundation's CSV

Obtain the foundation's CSV from the address in
[data/committed/SOURCE.tsv](data/committed/SOURCE.tsv). Obtaining the file
from that address was not run by the builder. Place the saved file next to
the repository and run the local parser.

```sh
python3 -I src/committed_parse.py ../gates-committed-grants-download.csv
```

The parser reads only the file you supply. It writes the grants table under
`out/` and compares it with the published snapshot. It drops purpose text
and keeps every other column as listed. The builder
ran this comparison on the saved source named in `SOURCE.tsv`. The
foundation replaces the list over time, so expect differences when you
obtain a later file. Check the update line and source hash.

## 5. Classify independently (optional)

### Paid grants

```sh
python3 -I reproduce.py --prepare-classification
```

Give a separate model [the reader brief](method/reader_brief.txt), the
generated `names.tsv` and the grants input. Keep the published roster,
expected output and rulings closed until the model has classified every
filed name. Save the model's results as `out/independent.tsv`, with a
header including `recipient_as_filed` and `class`.

```sh
python3 -I reproduce.py --compare-classification out/independent.tsv
```

The comparison needs one row per exact filed name. It lists every
difference from the final class, totals names, grants and paid dollars
for each direction of change, counts how often inclusion changes and
reports agreement with each original reader. Review the changed rows
against the public reasons. Expect some differences where identities
are unclear, where the same organisation has several filed names, or
where the author made a narrower ruling than the brief. Class differences
are counted by filed name. Compare proposed organisation names and groupings
by inspecting the model's other columns. The builder tested the comparison
with supplied classes and with a planted change. The independent reading
requires a model.

### Ten-year paid grants

```sh
python3 -I reproduce.py --figure paid-2015-2024 --prepare-classification
```

The prepared roster covers all 8,717 names. Follow the paid
instructions above for names on the 2017 to 2024 returns.
Give the model the [brief for the new names](method/reader_brief_2015_2016_names.txt)
for the remaining 2,783 names on the 2015 and 2016
returns. Use the same candidate columns for both sets and save the combined
results as `out/independent-ten-year.tsv`.

```sh
python3 -I reproduce.py --figure paid-2015-2024 --compare-classification out/independent-ten-year.tsv
```

The comparison counts all classified payees. The matching gift rule is
applied to grant rows during the rebuild.

### Committed grants

```sh
python3 -I reproduce.py --figure committed --prepare-classification
```

Give a separate model the [committed reader brief](method/reader_brief_committed.txt),
the generated `names.tsv` and the committed grants input. Keep the
published classifications, rulings and expected tables closed during the
reading. The original readers also saw purpose excerpts. For a closer
repeat, use the saved CSV alongside the published input. Classify the blank
grantee entry as `not_media`.

Save one row per exact `grantee` with a `class` column in
`out/independent-committed.tsv`.

```sh
python3 -I reproduce.py --figure committed --compare-classification out/independent-committed.tsv
```

The comparison counts class and inclusion changes by grantee name, sums
the grants and dollars for each direction of change, and reports agreement
with the original readers. Expect some differences where grantee names
are hard to identify or the rulings applied a narrower rule. The builder
tested the comparison with the published classes and a planted change.

## 6. The figures as posted

The figures under `posted/` have their own command and the same kind of verdict.

```sh
python3 -I reproduce_posted.py --verify-files --figure all
python3 -I reproduce_posted.py --figure all
python3 -I reproduce_posted.py --figure GO1 --self-test
```

The first checks every file of each figure's folder against its `MANIFEST.tsv`, and its pictures and its page against `SHA256SUMS`. The
second, for each figure, runs its `derive.py`, which recounts every number from `data/committed/` and must write `facts.tsv`,
`rows.tsv` and any builder values byte for byte as published; then runs `build/build.py --page-only`, which writes the page
without a browser, and compares its SHA-256 with `expected/page.sha256`; then reads the text of every element of the page and
compares it with `record.tsv` and `expected/elements.tsv`, and binds every number in `record.tsv` to `facts.tsv`
(`posted/common/record_check.py`). The last line is `REPRODUCED` on exit 0 or `NOT REPRODUCED` on exit 1. The self-test adds a
dollar to one counted grant in a copy of `data/committed/`; expect `NOT REPRODUCED`. GQ1 needs Pillow to draw the underlines on
its crops; the others need the standard library only.

To render the pictures, use a Python with Playwright for Python, its Chromium and Pillow, and add `--render`. The variable
`POSTED_CHROMIUM` names another Chromium executable. The pictures were rendered with Playwright for Python
1.62.0 and its Chrome Headless Shell
151.0.7922.34; this repository was rendered with Google Chrome
158.0.8127.88. Each folder's `expected/render_check.tsv` and
`REPRODUCE.md` say what that render produced. The pages decide the verdict; the render reports.

To compare the quoted purposes with the foundation's list, obtain its download from the address in
`data/committed/SOURCE.tsv` and run `python3 -I -B posted/common/check_quotes.py <the download> posted/*/quotes.tsv`.
The last line is `QUOTES MATCH` or `QUOTES DIFFER`. A later download can differ from the copy the figures used.

`POSTED.md` is written by `python3 -I -B posted/common/render_posted_page.py` from `posted.tsv`; add `--check` to compare.
