# Rebuild the figures from this repository

Run the commands from the repository root. Use Python 3.10 or newer.
All build outputs go into new folders under `out/`.

## 1. Check the supplied files

```sh
python3 -I reproduce.py --verify-files
```

The manifest covers both figures. Each listed file must pass. The command
exits with status 1 if a file is missing or has a different SHA-256.

## 2. Rebuild and compare

```sh
python3 -I reproduce.py
python3 -I reproduce.py --figure committed
python3 -I reproduce.py --figure all
```

The first command rebuilds the paid figure, the second rebuilds the
committed figure, and the third runs both with a single verdict. For each
figure the command joins grants to classifications and compares its tables,
HTML and text, numbers and geometry ledgers against `expected/` or
`expected/committed/`. The counts, dollars, names and printed text must match exactly.
Geometry can differ by up to 0.01 CSS pixels. It reruns the figure checker's
16 checks and their controls. The last line is `REPRODUCED` on exit 0
or `NOT REPRODUCED` on exit 1.

```sh
python3 -I reproduce.py --self-test
python3 -I reproduce.py --figure committed --self-test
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

It downloads the 8 IRS public XML files listed in `data/returns.tsv`
into the new output folder. It writes `parsed_grants.tsv` and
`comparable_grants.tsv`, the latter using the column conventions of the
published input table. It checks the EIN, filing period, grant count and
amounts, the filing's own total line and the aligned columns of each
grant row. It reports any differences by year and field. The local
parser was tested on saved copies of the 2021 and 2024 returns.

On 6 December 2026 the author ran this comparison with `--xml` on copies of
all eight returns fetched from the addresses in `data/returns.tsv`. Every
year's row count, names, amounts and filed total line match. The column
`grant_purpose` differs in 2020, 2022 and 2023 (1,518, 1,534, 1,755 rows), where
the table's text came from a second extraction. Expect the same result:
three FAIL lines naming `grant_purpose` and exit status 1, until the table is
replaced. Report any other difference you find.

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
and leaves website cells containing an email address blank. The builder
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
