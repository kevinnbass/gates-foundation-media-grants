# Checks: what was compared with what, by script, and the result

No person checked the figure or its tables. Every comparison below was made by script.

## Made by the scripts in this folder

`python3 -I -B figures/GR5-us-program-roster/check_entry.py --out out/gr5-check` (`REPRODUCE.md`, part 1) makes six checks and prints
one line for each; the lines quoted are the lines it prints.

1. `derive.py` writes `grants.tsv`, `rows.tsv`, `divisions.tsv`, `facts.tsv` and `record.tsv` again from `data/committed/`, and each is
   compared with this folder's, byte for byte. It prints: `tables: grants.tsv, rows.tsv, divisions.tsv, facts.tsv and record.tsv rebuilt from data/committed/: the same bytes as this folder's`
2. `build/build.py --page-only` writes the page from `record.tsv` and the repository's fonts, and its sha256 is compared with
   `expected/page.sha256`. It prints: `page: figure.html has the sha256 in expected/page.sha256`
3. Every element of `elements.tsv` (each text element of the page, read from the browser's render) is compared with its row of `record.tsv`: the same ids in the same
   order, the same text. It prints: `elements: 223 elements in elements.tsv, each the text of its row of record.tsv`
4. `check_entry.py` counts the list again with its own code, not with `derive.py`'s, from the three tables of `data/committed/`, and
   compares the page with that count, row by row: the place; the name with the organisation name `data/committed/grantee_classification.tsv`
   groups the grants under (its one typographic apostrophe drawn straight); the colour of the class mark and of the bar with that
   table's class; the number of grants filed under the division; the amount, rounded to the dollar, half up; the bar's length on the
   one scale (395 CSS pixels for the largest amount, 1.5 at the least), to 0.006 CSS pixels; then the title's three numbers and the
   legend's three counts and their mark colours. It prints: `as drawn: 53 names, 53 class marks, 53 grant counts, 53 amounts and 53 bars on the page equal this script's own count from data/committed/, and so do the title's three numbers and the legend's three counts`
5. Sentences, tested against the same count. It finds every sentence of the figure (its texts as drawn), of `claims.tsv` (its columns
   claim and rests_on) and of `LIMITS.md` that contains one of the words every, everything, only, none, most, largest, first, all, each or last, and requires a test
   for each; a sentence of the figure quoted in `LIMITS.md` takes the figure's test. The tests:
   - the subtitle ("Every media organisation ... largest first, with the dollars filed under that division and the number of such
     grants"): the names drawn are the organisations with a grant filed under the division, each once, none missing and none added;
     the amounts never rise down the list; each amount and grant count is the count's;
   - the first note ("A grant filed under several divisions is divided equally among them; it is counted here once"): each
     organisation's dollars are the sum of its grants' amounts, each divided by the number of divisions its grant lists, and its count
     is its number of such grants; the drawn counts add to the number of distinct grants, 144;
   - the second note ("Only the dollars filed under "U.S. Program" are shown"): every amount drawn, and the title's, is the dollars filed
     under the division; for each of the 26 organisations with more on the list the drawn amount is not their whole-list total;
   - every row of `claims.tsv`, read against this folder's `rows.tsv` and the page: each name it gives is a name drawn; each place,
     amount and number of grants it gives after a name ("comes 15th", "in 9th place", "next after NPR", "two places below TED", "with
     $10,000 in 1 grant", "$1,291,000 is committed to it") is that row's; each class it gives (row 33: the three names called journalism
     organisations) is the row's, and a blue square (colour #3A6EA5, square corners, not turned) is drawn for each journalism
     organisation it names and for no other; the class counts of row 28 are those of `rows.tsv` and of the legend as drawn; every other
     number in it is a number of this folder's tables or of the count; a capitalised word left over, not a name drawn, is refused as a
     name off the roster. A problem is reported with its kind: a name, a place, a number, a class or a class mark;
   - the rows with one of the words: row 4 (each media grant filed under a division): the count finds 4 grants of the list
     with no division, none of them to a media organisation; rows 6, 42 and 44 (every, all): the names drawn are the
     53 of the count, in its order; rows 12 and 47 (Education Week first): its dollars exceed each of the other 52 and it is drawn
     first; row 47 also: 14 organisations with more than NPR under the division; rows 42 and 43 (the last line): Washington Association of Black Journalists,
     with less than each of the other 52, is drawn last; row 28 (not only news outlets): three classes, 24 of the 53 not news
     outlets; row 33 (each of the three): each a journalism organisation, drawn with a blue square;
   - seventeen sentences of `LIMITS.md`, each written again from the count and required word for word, then tested: the order of
     equal amounts (by the line on which the list first prints a grant of theirs; the count is sorted by that line, so the word-for-word
     rewrite does the work here); the 13 grants that list two divisions, how they are counted, and what the 144 grants come to on the
     list and under the other division; rounding half up (the one amount not a whole dollar, the title's total, the 53 drawn amounts
     adding to it); the 26 with dollars under other divisions; the bars' one scale and the two bars at the least length; the one
     typographic apostrophe; the 54 names the list prints behind the 53 drawn, the 37 drawn names that are not the name the list
     prints, and the one drawn amount that adds grants listed under two names (The WNET Group); and two sentences on listed names (a
     grant counted where the classification groups its listed name; `grants.tsv` giving each grantee as the list prints it), tested by
     comparing each of the 144 rows of this folder's `grants.tsv` (grant id, the grantee as the list prints it, the organisation) with
     this script's own count.
   It prints: `sentences: 76 tests of the sentences of the figure, claims.tsv and LIMITS.md, among them every sentence there that contains every, everything, only, none, most, largest, first, all, each or last tested against the count, and every row of claims.tsv read at rows.tsv and the page: all true`
6. Every row of `claims.tsv` is written again from the same count, names and numbers in their places, and must be the same, word
   for word, in its columns claim, kind (fact, or the author's reading) and rests_on; a difference is reported with its row, column and
   kind. The column sentence_as_posted, the sentence of the text that the row restates, is compared by no script in this folder: the
   texts are not in it. It prints: `claims: 47 of 47 rows of claims.tsv (claim, kind and rests_on) written again from the count, word for word`

`python3 -I -B figures/GR5-us-program-roster/check_entry.py --out out/gr5-self-test --self-test` (`REPRODUCE.md`, part 2) then plants
thirteen faults, each in a copy, and requires the check named to refuse the copy; a fault counts as caught only when that check ran and
reported it:
1. one EdSurge grant raised by $1,000,000 in a copy of `data/committed/grants_committed.tsv`: the amount the figure prints for EdSurge
   changes, from $6,022,358 to $7,022,358 (check 1);
2. a name changed on the page (Education Week drawn as Education Weekly) (check 4);
3. a class mark changed on the page (EdSource drawn with the journalism organisation mark) (check 4);
4. an amount changed on the page (EdSurge drawn as $6,022,359) (check 4);
5. a bar drawn 10% short (The 74) (check 4);
6. two rows swapped (places 2 and 3) (check 5);
7. a sentence with "every" and no test added to `LIMITS.md` (check 5);
8. NPR's place changed from 15th to 14th in `claims.tsv` (checks 5 and 6, each as a place);
9. the names drawn that are not the name the list prints counted as 36, not 37, in a copy of `LIMITS.md` (check 5);
10. the dollars counted under the other division changed by 50 cents, $7,463,134.00 for $7,463,134.50, in a copy of `LIMITS.md` (check 5);
11. NPR's dollars changed from $1,291,000 to $1,291,001 in `claims.tsv` (checks 5 and 6, each as a number);
12. Solutions Journalism Network written Solutions Journalism Networks in `claims.tsv` (checks 5 and 6, each as a name);
13. the three names of row 33 called news outlets, not journalism organisations, in `claims.tsv` (checks 5 and 6, each as a class).
It prints one line for each, each naming the check that refused it, and ends `NOT REPRODUCED` (`REPRODUCE.md`, part 2).

`build/build.py`, when it renders, fails on a page that overflows, a text outside the margins, two texts that overlap, a clipped text or
an amount over its bar. Rendered from this folder with Google Chrome 158.0.8127.88 (not the build the picture was made with), it printed
`rendered: figure.png 2625 x 3000; 223 text elements, none overlapping, none outside the margins, none clipped; elements.tsv written`;
its `elements.tsv` was this folder's byte for byte, and `build/build.py --compare` printed
`byte-identical: no; mean difference per channel 8.361 of 255; grey correlation at 64 x 64 0.99378` (`REPRODUCE.md`, part 4).

## Made on this folder's table, by a script that is not in it

- The 144 rows of `grants.tsv`, against the saved download itself (made on this folder's table, by a script that is not in the folder:
  it needs the download, which the repository does not hold). It read the foundation's saved download (S1 in `sources.tsv`) and
  compared each of the 144 rows of `grants.tsv` (grant id, grantee as printed, division as printed, date and amount) with the
  download's own row: 144 of 144 the same. It compares rows, not the figure's sums, counts or classes.

## Made before this folder was written, by a script that is not in it

- The picture's own page. The page `build/build.py` writes has the sha256 of the page the picture was rendered from,
  `be942f9a561792a088108b5e15d1b2c6a5a5e3964722c87c730469920bc2c726`, and every element of that render (id, text and order) equals
  `elements.tsv`. That page and that render's element table are not in this folder.
- The author's own check script (not in this folder) recounted the figure from the repository's grant table joined to its
  classification (commit 026fdf9; the same three files as at 234ad7d) and compared, for this picture and the page it was rendered
  from: the title's $65,446,196 in 144 grants to 53 organisations; all 53 lines (place, name, grants, dollars) in order; the legend's
  29, 7 and 17; on the page each line's mark shape and colour against its class and each bar's colour and length. Its lines for this
  figure: 15 `OK`, none differing. Its planted faults were run on an earlier page of this figure, on which The 74's amount was drawn
  as $4,645,620; there it reported 4 of this figure's lines as differing.

## Not compared

The classification of grantees, and which listed names are grouped under one organisation, are the author's: no script here tests
them. The list is the foundation's as downloaded (updated 1 December 2026); a later download can differ. No source in `sources.tsv`
says that the list applies today's divisions to old grants (the figure's first note, and `LIMITS.md`), and no script tests it: the
tables show only that grants committed from 1998-02 on are filed under "U.S. Program" (`grants.tsv`). The picture was rendered again
with the build it was made with (Playwright for Python 1.62.0, Chrome Headless Shell 151.0.7922.34; `REPRODUCE.md`) and equals
figure.png byte for byte. That render was run once, from this folder's files, outside the scripted checks above; it printed
`byte-identical: yes; mean difference per channel 0.000 of 255; grey correlation at 64 x 64 1.00000`. A render with Google Chrome
158.0.8127.88 gives a picture alike but not byte-equal.
