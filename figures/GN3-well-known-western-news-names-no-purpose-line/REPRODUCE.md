# Reproduce this figure

The tables under record/ are plain tab-separated text with no quoting (a quotation mark is an ordinary character); the tables the build writes are plain tab-separated text too.

Needs Python 3 and Pillow (the bytes here were made with Python 3.14.4 and Pillow 12.1.1, build/requirements.txt). The scripts run with `-I`, which leaves out packages installed for one user alone: install Pillow where `python3 -I` finds it.

From this folder:

```
python3 -I -B build/reproduce.py --out ../gn3-rebuild
python3 -I -B build/check.py
```

`build/reproduce.py --out DIR` runs `build/make_record.py --out DIR/record.tsv`, then `build/build.py --record DIR/record.tsv --outdir DIR`, then `build/check.py`, and compares record.tsv, elements.tsv, render_log.tsv and figure.png with the files here. It prints one line a step and ends with `REPRODUCED` or `NOT REPRODUCED`. DIR must not exist.

Files: figure.png (3000 by 3000); record.tsv (every number the figure prints, with the file it was read from and that file's sha256); elements.tsv (every string and mark, with the record rows it rests on); render_log.tsv (each draw call's box); quotes.tsv (the 73 purpose lines whole); claims.tsv (the sentences for use beside the picture); sources.tsv; LIMITS.md; CHECKS.md; build/strings.tsv (the fixed words of this figure); build/fonts/ (Inter, with its licence); MANIFEST.tsv and MANIFEST.sha256 (each lists every file but the two manifests).

The picture has not been posted.
