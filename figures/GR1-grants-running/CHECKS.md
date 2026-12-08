# Checks: what was compared with what, by script, and the result

No person checked the figure or its tables. Every comparison below was made by script.

## Made by the scripts in this folder
- `python3 -I -B figures/GR1-grants-running/reproduce_figure.py --out out/gr1-checks --self-test` recounts the four tables, `facts.tsv` and `rows.tsv`
  byte for byte from `data/committed/`, checks that every fact `record.tsv` cites equals the recount, and that every number written in digits in a printed
  text is a cited fact's value, a year in its key, a cited list's length, or a number of column `fixed` with its reason (the title's 2027 is
  one); numbers written as words are not read; and it writes the page;
  it prints `PASS | page figure.html SHA-256 4003b115ad8000fc equals expected/page.sha256` and ends `REPRODUCED`.
  Its planted faults (the list SELF_TESTS in `reproduce_figure.py`), each counted as caught only when the recount ran and a fact the
  figure prints changed:
  1. one media grant listed 12 months longer in a copy of data/committed/ (the first, in grant_spans.tsv's order, whose organisation then has a grant running in one more calendar year up to 2029).
- `python3 -I -B figures/GR1-grants-running/build/check_claims.py` finds every number of each sentence of `claims.tsv` in what it rests on: a fact's
  value, its key, the rule in its `how` column, the number of facts under a key, or column `fixed` with its reason; and every capitalised
  word after the sentence's first among the capitalised words of `facts.tsv`'s values and `record.tsv`'s texts, or the names of the months. It prints `claims: PASS (12 claims)`.

## Made before this folder was written, by a script that is not in it
Made with the author's own check script (not in this folder); the results are given as it printed them.
- The page against a recount from the repository's `data/committed/grants_committed.tsv` joined to
  `data/committed/grantee_classification.tsv`, as they stood at the repository's commit 026fdf9 (the same files as at 80b22f2), with the rule that a grant runs from the month of its date for its listed duration: the
  33 yearly counts drawn on the strip, 1997 to 2029 (`input/tables/running_by_year.tsv` holds 34 rows, through
  2030, whose count is 0 and is not drawn), with each column's height and colour; the
  organisations with a grant running in ten or more calendar years, with their years, in order; every bar of those rows (its row, its
  first and last month, red where and only where it is listed to run into 2027 or later, its place and length on the strip's scale);
  each row's class marker; the two groups below by name; the title, notes and foot word for word. The same script compared GR6, the
  other figure made from these tables. Its output: 32 lines `OK`, none `DIFF`, ending `== differences: 0`. On a copy with seven
  planted faults it printed 7 lines `DIFF`.

## Not compared
The classification of grantees, and which listed names are grouped under one organisation, are the author's. The list is the
foundation's as downloaded (updated 1 December 2026); a later download differs. The picture was rendered again with the build
it was made with (Playwright for Python 1.62.0, Chrome Headless Shell 151.0.7922.34; `REPRODUCE.md`) and equals figure.png byte for byte.
That render was run once, from this folder's files, outside the scripted checks above; it printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`.
