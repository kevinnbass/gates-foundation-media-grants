# Checks: what was compared with what, by script, and the result

No person checked the figure or its tables. Every comparison below was made by script.

## Made by the scripts in this folder
- `python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out out/gr6-checks --self-test` recounts the four tables, `facts.tsv` and `rows.tsv`
  byte for byte from `data/committed/`, binds every fact `record.tsv` cites to the recount and each number a row prints to the numbers
  of the facts it cites (their values, the years in their keys, a list's length) or to column `fixed`, and writes the page;
  it prints `PASS | page figure.html SHA-256 52c948aeb7579395 equals expected/page.sha256` and ends `REPRODUCED`.
  Its planted faults (the list SELF_TESTS in `reproduce_figure.py`), each counted as caught only when the recount ran and a fact the
  figure prints changed:
  1. one organisation's first media grant dated one year earlier in a copy of data/committed/ (the first organisation, in grant_spans.tsv's order, whose first grant is dated after 1997).
- `python3 -I -B figures/GR6-who-joined-when/build/check_claims.py` finds every number of each sentence of `claims.tsv` among the numbers of what it rests
  on (a fact's value, its key, the rule in its how column, the count of facts under a prefix, or column `fixed`), and every
  capitalised word in `facts.tsv` or `record.tsv`. It prints `claims: PASS (22 claims)`.
- `POSTED_CHROMIUM="$(command -v google-chrome)" python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out out/gr6-render-checks --render`
  makes the same comparisons, renders the page with the browser `POSTED_CHROMIUM` names and compares the picture with `figure.png`.
  With Google Chrome 158.0.8127.88, not the build the picture was made with (`REPRODUCE.md`), it prints
  `byte-identical: no; mean difference per channel 13.957 of 255; grey correlation at 64 x 64 0.99753` and ends `REPRODUCED`.

## Made before this folder was written, by a script that is not in it
Made with the author's own check script (not in this folder); the results are given as it printed them.
- The page against the published tables: for each of the 30 years 1997 to 2026, its count and its organisations by name, largest
  total committed first; the counts 95, 89, 51 and 17; each name's class marker; the organisations of 2025 and 2026, and only those, in
  red; the notes and the foot word for word. The same script compared GR1, the other figure made from these tables. Its output for the two figures together: 32
  lines `OK`, none `DIFF`, ending `== differences: 0`. On a copy with seven planted faults it printed 7 lines `DIFF`.

## Not compared
Whether each printed name equals the name its row cites (two are printed with a straight apostrophe where the tables have a
curly one). The classification of grantees, and which listed names are grouped under one organisation, are the author's. The list is the
foundation's as downloaded (updated 1 December 2026); a later download differs. The picture was rendered again with the build
it was made with (Playwright for Python 1.62.0, Chrome Headless Shell 151.0.7922.34; `REPRODUCE.md`) and equals figure.png byte for byte.
That render was run once, from this folder's files, outside the scripted checks above; it printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`.
