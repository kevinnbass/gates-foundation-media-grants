# Bill Gates's foundation has committed $105.7 billion, from vaccines to cows

The Gates Foundation lists 42,796 grants with $105.7 billion committed since 1994. The purposes it prints name vaccines, polio, malaria, schools, farms, family planning, public libraries, cows and toilets. Each bar adds up the grants whose stated purpose names that thing.

![Bill Gates's foundation has committed $105.7 billion, from vaccines to cows](CARD.png)

## The rows behind it

- [EVIDENCE.tsv](EVIDENCE.tsv): every word and number on the card, the exact words of its source, the address and the place in it.
- [tables/farming_left_out.tsv](tables/farming_left_out.tsv): two grants that have the word only in a name (a person, a place)
- [tables/grants_by_subject.tsv](tables/grants_by_subject.tsv): every grant behind every bar
- [tables/subjects.tsv](tables/subjects.tsv): each subject with its grants, dollars, first and last year and the rule for the word
- [tables/whole_list.tsv](tables/whole_list.tsv): the whole list in numbers: rows, dollars, first and last day

## What stands against it

- A grant that names a thing is not all for that thing. Some name vaccines beside other medicines.
- A grant that names two of them is counted in full in both bars (polio and vaccines share $2.4 billion), so the bars must not be added up.
- We picked the twelve; they are not the twelve largest. Tuberculosis has $7.2 billion, tobacco $462 million; both stand in tables/subjects.tsv.
- Schools has university schools in it, too.
- Toilets and cows together are under half a percent of the $105.7 billion.
- Committed is not paid out. The dollars are those of each year, not adjusted for prices.

## Sources

- Gates Foundation, list of committed grants, whole download, updated December 1, 2026: https://www.gatesfoundation.org/about/committed-grants/download

We link the pages and don't copy them here. `SOURCES_SHA256.txt` has the sum of each copy we read.

## Check it

Download the foundation's list, name it `gates-committed-grants-download.csv` and put it into a folder `papers` in this directory (its sum is in SOURCES_SHA256.txt; the foundation replaces the list, so a newer copy gives newer numbers). Python 3.11 or later. From this directory:

```sh
python3 -I code/recount.py .
sha256sum -c MANIFEST.sha256
```

Success ends with `recount: PASS`. It counts all twelve bars and the sum of the whole list again, with its own reader. `code/make_tables.py` made the tables, `code/make_spec.py` set the words and bars of the card.
