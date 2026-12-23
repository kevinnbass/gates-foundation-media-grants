# Where are the grantees on grants to serve Africa?

[See the figure](figure.png) · [Read the limits and alternative counts](LIMITS.md) · [What the checks cover](CHECKS.md)

The [foundation's grant list](../../data/committed/grants_committed.tsv) and [earlier media calculation](../../posted/GR4-region-served-four-regions/) are already in this repository. Use the same snapshot. A fresh download can have different rows. This folder contains the figure, the country assignments and all the calculations, including the grant-level numbers.

## Reproduce the results

Run from this folder in a checkout of the repository. The tables require only Python. The drawing uses Pillow with FreeType, WOFF2 support and libraqm. The reference environment was Python 3.14.4 with Pillow 12.1.1, FreeType 2.14.2, libraqm 0.10.4 and zlib 1.3.1. The Inter and Newsreader variable fonts and their licenses are in [build/fonts](build/fonts/).

```sh
set -eu
python3 -IB check_tables.py
out=$(mktemp -d)
python3 -IB check_entry.py --out "$out/check"
sha256sum -c SHA256SUMS
```

The second command with Python also runs the table checks. Use the first by itself if you have no graphics libraries. For a direct redraw and a separate copy of every table use fresh output folders.

```sh
set -eu
out=$(mktemp -d)
python3 -IB derive.py --out "$out/tables"
python3 -IB build/build.py --record record.tsv --out "$out/drawing"
for name in rows facts by_group by_country by_recipient sensitivity gr4_control
do
  cmp "$name.tsv" "$out/tables/$name.tsv"
done
for name in record.tsv elements.tsv layout.tsv figure.png
do
  cmp "$name" "$out/drawing/$name"
done
```

No script replaces an existing output directory. To test the two checks, run these separately. Each should fail and exit with status 1. The first increases a commitment by one dollar in memory. The second changes a drawn value in memory. Neither alters the files in this folder.

```sh
python3 -IB check_tables.py --self-test
python3 -IB check_entry.py --self-test
```

## Follow a number

Start with [claims.tsv](claims.tsv) and [record.tsv](record.tsv). A space separates keys in the claims file. A semicolon separates keys in the record. Each key points to a row of [facts.tsv](facts.tsv), which gives the calculation and its table. [elements.tsv](elements.tsv) records what the renderer drew. [layout.tsv](layout.tsv) gives the boxes in pixels.

In [rows.tsv](rows.tsv), `source_record` is the record in the repository's grant table with the header counted as 1. Use the grant ID when searching the foundation's download. For each grant divide the commitment by the number of labels separated by a vertical bar. The Africa column holds this share if AFRICA occurs and zero otherwise. Exact amounts are integers or fractions. Round only for display.

The [group table](by_group.tsv) and [country table](by_country.tsv) compare six calculations. The [grantee table](by_recipient.tsv) gives the four calculations on grants naming Africa. Look for `equal_split` to follow the picture. Filter to `africa_only` to drop grants naming other regions too. The `multi_split` rows give the remaining share. The `full_grant` rows use full commitments. The other tables also show `whole_list` and the earlier media selection, `gr4_split`. [Sensitivity tests](sensitivity.tsv) show other groupings and denominators. [GR4 controls](gr4_control.tsv) compare the media selection with its earlier results.

[Sources](sources.tsv) and [input hashes](input/pins.tsv) identify the inputs, including the [country map](input/country_region_map.tsv). [MANIFEST.tsv](MANIFEST.tsv) covers every file in the entry except itself. [SHA256SUMS](SHA256SUMS) records the digests of the figure and of README.md.
