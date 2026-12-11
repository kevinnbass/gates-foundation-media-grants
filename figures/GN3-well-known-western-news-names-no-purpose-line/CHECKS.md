# Checks

No person has checked anything in this folder.

## Made by a script in this folder

`python3 -I -B build/check.py` runs these tests on the files of this folder; each has one or more planted faults, made in memory, that its own test must refuse:

- T01 manifests list every file but themselves, with its sha256
- T02 every record row names its file and sha256
- T03 every figure recounted from the grants table and organisations.tsv
- T04 the fixed strings stand word for word; three foot lines
- T05 the rows: as the record, in order of the sum, no rank number, the BBC row the BBC alone, no total beyond the 19
- T06 no purpose line on the card: no quotation mark, no six words of any of the 73 lines, no band
- T07 quotes.tsv holds all 73 purpose lines whole
- T08 the card: no word that says money moved (the fixed foot sentence aside), no ranking word or superlative, no word of motive outside the quotation
- T09 the folder: no pronoun for a person, no person as chooser, no word of motive or of money moved outside the quotations
- T10 claims: fixed strings, 280 characters or fewer, each says committed and no word of money moved
- T11 layout: inside the page, no text or bar over another
- T12 colour: no red; the bars one colour
- T13 the one large number: the sum of the 19 rows, at the top, at least twice the size of any other type
- T14 no other dollar figure drawn larger than a row sum; the large number directly over the headline

The planted faults, by kind: file changed, empty sha256, sum off by one, string reworded, rank number, other body in bbc row, total beyond the rows, quotation mark drawn, purpose line drawn, purpose line listed, band drawn, large number off, large number drawn other, large number small, dollar figure larger, line between number and headline, large number low, line missing, money moved word, ranking word, superlative, motive word outside quotation, motive abbreviation, pronoun for person, person as chooser, claim without committed, overlap, red fill.

Its last line on these bytes: `ENTRY CHECK: PASS (14 of 14 tests pass; 28 of 28 planted faults refused)`.

`python3 -I -B build/reproduce.py --out DIR` rebuilds record.tsv, the picture, elements.tsv and render_log.tsv from this folder and compares them byte for byte; its last line is `REPRODUCED`.

## Made before this folder was written, by scripts that are not in it

- Every row's sum, number of grants and years, the total of the 19, and the 97 news outlets with their sum and grants were recounted by two routes (grant rows by listed grantee name; the rows of organisations.tsv) and matched the input tables for all 19 rows.
- The purpose line of each of the 73 grants was read from the foundation's download (sha256 in sources.tsv) by grant id; each of the eight lines that could stand at the top matched its row there, and each cut is the end of its line.
- The files of this folder were searched for machine paths, folder names and words of how the work was organised; none was found.

What is not tested here: whether the foundation's list is complete or current after 1 December 2026; what any outlet published.
