# Checks for the Africa comparison

No person has checked anything in this folder.

## Reader checks

Run [the reproduction commands](REPRODUCE.md) from this folder. The calculation needs the grant list and the earlier media comparison in the same repository. No download is made.

1. `check_tables.py` checks the input digests and recomputes the seven calculation files. It also recounts with whole numbers in units of one sixtieth of a dollar. This allows exact division for every service-label count here. It reconciles the country, name and sensitivity totals, then checks the earlier media figures.
2. `check_entry.py` adds the inventory and picture checks. It checks source references and claim links, the WHO names and country labels, the three Rotary grants, the single-label comparison, the five location groups and both denominators. The US and Europe share uses the sum before rounding.
3. The figure script computes all 32 labelled items and marks from [facts.tsv](facts.tsv). It compares the prepared record before rendering. Its layout check refuses overlapping or out-of-bounds labels. The entry check compares the drawn text and marks to the prepared record. It also checks the lengths of the colored bars against exact dollar shares and the scale printed above them.
4. The output comparison is byte for byte, including the PNG. A different font rasterizer or image library can change a picture without changing any counts. Check the tables separately if the picture differs.

On success, `check_tables.py` prints these lines.

```text
All 7 derived tables match byte for byte.
Grant IDs and allocations match for 42796 source rows, including 524 GR4 controls.
Integer sixtieths reproduce the counts, amounts, shares and ranks of 8858 rows.
44 GR4 region comparisons match the published values.
REPRODUCED
```

The last line from `check_entry.py` on success is as follows.

```text
REPRODUCED  32 picture elements, 12 claim references and the complete figure
```

## Checks against the original list

A script outside this folder made this comparison before the folder was written. The original CSV is source S1 in [sources.tsv](sources.tsv). It is outside the repository. The [grant table](../../data/committed/grants_committed.tsv) is source S2. Its digest is in [input/pins.tsv](input/pins.tsv). In [rows.tsv](rows.tsv), `source_record` refers to S2, counting the header as record 1. Read both tables with a tab delimiter and standard CSV quoting. A doubled quotation mark inside a quoted field represents one quotation mark.

The saved download was compared with the repository table on every grant ID, commitment month, amount, grantee, city, country and region served. Two fields lost a trailing nonbreaking space in the table, the name on INV-106627 and the city on INV-096279. The differences do not change the region or the amount. All 42,796 grant IDs were retained. The [download record](../../data/committed/SOURCE.tsv) identifies the snapshot. This comparison requires that snapshot and is separate from the reader checks.

The numerical checks do not tell us where the money was spent. The choice of a geographic grouping or an equal division among regions is open to a reader to change.
