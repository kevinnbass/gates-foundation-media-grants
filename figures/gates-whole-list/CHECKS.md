# What was compared with what

No person checked the pictures or their tables. Every comparison here was made by script.

## Made by the scripts in this folder

Each is run by a command in `REPRODUCE.md`; the lines quoted are the lines the script prints.

1. `check_entry.py` rebuilds the tables from `data/committed/` and `input/` and compares them with this folder's, byte for byte. It prints: `tables: facts.tsv, rows.tsv and record.tsv rebuilt from data/committed/ and input/: the same bytes as this folder's`
2. `check_entry.py` writes both pages from the rebuilt `record.tsv` and compares their sha256 with `expected/page.sha256`. It prints: `pages: figure.html and figure_2.html have the sha256 in expected/page.sha256`
3. `check_entry.py` compares every element of `elements.tsv` (as the browser drew it) with its row of `record.tsv`. It prints: `elements: 542 elements in elements.tsv, each the text and mark value of its row of record.tsv`
4. `check_entry.py` looks for every number and every listed name of `claims.tsv` in the text of the elements each claim names. It prints: `claims: 15 of 15 claims: every number and every listed name stands in the elements the claim names`
5. `check_entry.py` reads every amount of `data/committed/grants_committed.tsv`. It prints: `whole dollars: 42796 of 42796 amounts on the list are whole dollars: no amount drawn to the dollar is rounded`
6. `check_entry.py` requires every line of `input/names_printed_apart.tsv` to show a tie the list prints between its two names: yes in `one_name_holds_the_other`, or something other than no in one of the three columns after it (`rare_words_of_the_name_in_common`, `initials_of_one_name_in_the_other`, `website_domain_in_common`). It prints: `ties: 48 of 48 lines of input/names_printed_apart.tsv show a tie the list prints between the two names`
7. `check_entry.py --self-test` changes one amount in a copy of the list and requires a number the pictures print to change. It prints: `self-test: one GAVI Alliance grant raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: the drawn total of place 1 (r1_usd) reads $6,456,053,084 against $6,455,053,084: the changed copy is caught`
8. `check_entry.py --self-test` also adds a line with no tie to a copy of `input/names_printed_apart.tsv` and requires check 6 to refuse it. It prints: `self-test: a line with no tie added to a copy of input/names_printed_apart.tsv (line 50): refused by check (6)`
9. `build/build.py`, when it renders, fails on a page that overflows, a text outside the picture, two texts that overlap, a clipped text, or a bar of the size bands not drawn at its set width (value times one scale). It prints: `built: 542 elements`

No script in this folder rebuilds `input/names_printed_apart.tsv`, and the choice of which names are paired in it is the author's; check 6 tests only that each pair shows a tie the list prints.

The title of picture 1 gives the total as $105.7 billion: $105,742,498,514 rounded to one decimal, half up. Every other amount drawn to the dollar is whole dollars (check 5).

## Made before this folder was written, by a script that is not in it

- The author's own check script (not in this folder) parsed the foundation's saved download (S1 in `sources.tsv`) itself and compared every drawn number and name of the two pictures with it, and every note under a row with the totals and places of the names the list prints apart and with the rule the notes follow: 0 findings. It measured every bar in the rendered pages (each bar is its value times one factor within its set, to 1.0 px at 3000 pixels wide):
  - picture 1, the whole list as one bar: 3 bars; every bar within 1.0 px of its value times one factor
  - picture 1, the forty name bars: 40 bars; every bar within 1.0 px of its value times one factor
  - picture 2, the ten size-band bars (one scale for both kinds): 10 bars; every bar within 1.0 px of its value times one factor
  - picture 2, the 25 grant bars: 25 bars; every bar within 1.0 px of its value times one factor
  Its planted faults, each rejected for its own reason (31 of 31):
  - a total changed by one dollar
  - a name changed (the World Health Organization row given its offices' name)
  - a year moved
  - a grant date moved
  - a share changed
  - a bar drawn at the wrong value
  - a note amount changed
  - a note place changed
  - a note dropped
  - the diamond removed
  - the word "paid" beside an amount
  - "gave" in the claim
  - a place with names added
  - a name's total with the names printed apart added in, written in a text
  - a sentence that says more of Gates Medical Research Institute than the list prints
  - an element missing from the table
  - an element missing from the page
  - a curly quotation mark
  - the source line removed
  - a sum of five names printed apart, drawn at place 7
  - the sum of all 15 names printed apart, drawn at place 3
  - the largest of them changed to the second largest (place 15)
  - a name the input table does not pair, drawn at place 8
  - a foot that says the labels are divided equally
  - a claim over 280 characters
  - "hold" said of dollars on a picture
  - money that "sits" in the notes
  - a named addressee added to the closing question
  - one size-band bar drawn 10% short (the 35.4% dollar bar)
  - one name bar of picture 1 drawn 10% short (place 5)
  - one of the 25 grant bars drawn 10% short (place 4)
  And its control, a build of picture 2 whose band bars are not on one scale: `band bars off the scale: z1_gbar, z2_dbar, z3_dbar`.
  Three of the 31 (lines on 'the claim' and 'the closing question') were planted in a short text written to go with the pictures; that text is not in this folder.
- A recount, from `data/committed/grants_committed.tsv`, of the tables the pictures were first drawn from (23 totals of the list and the forty largest names; not in this folder) and of the 48 lines of `input/names_printed_apart.tsv`, by a script that is not in this folder: `recount: SAME (0 differences) over 23 totals, 40 names and 48 lines of names printed apart`.
