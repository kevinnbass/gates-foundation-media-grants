# $23 with a subject attached for every $1 newsrooms could spend freely

The Gates Foundation's own list says what each grant is for. Of the $283 million it has committed to news outlets since 1998, $245 million names a subject and $11 million is general support. NPR, The Guardian, CNN, the BBC and 15 other big names got no general support at all.

![284 Gates Foundation grants to news outlets, 1998 to 2026, each a block: $245 million names a subject, $11 million is general support, $28 million is for other uses or names no subject](CARD.png)

| What the grant's line says | Grants | Committed | Of every dollar |
|---|---:|---:|---:|
| It names a subject | 220 | $244,503,056 | 86.3 cents |
| "general operating support" or "costs": the newsroom decides | 27 | $10,796,444 | 3.8 cents |
| Other uses, or no subject named | 37 | $27,911,792 | 9.9 cents |
| All | 284 | $283,211,292 | 100 cents |

Of the $244.5 million with a subject, $170.6 million is for global health and development, $60.8 million for education, $5.3 million for both and $7.8 million for anything else.

**NPR.** It has 12 grants with $26,085,165. Each one names global health, education or both. NPR, asked about its Gates money, wrote in 2014: "They don't get to pick what stories we cover or how we approach a given beat." Nothing here disproves that.

**The 19 big names.** They have 73 of these grants with $119,953,806, and none is general support. They are well-known names in the United States and Western Europe with $1.5 million or more: NPR, The Guardian, The Telegraph, Le Monde, GBH, Semafor, Univision, El País, Der Spiegel, WETA, CNN, NBC News, the BBC, Foreign Policy, the Financial Times, The Associated Press, The Economist, The Atlantic and The Independent. ProPublica isn't among them. Its one grant, $1,000,000 in August 2010, is general support. Less famous outlets with as much Gates money aren't among them either. Some of those did get general support, EdSource and Education Week the most.

**The foundation's own words.** Its glossary says: "The foundation funds work that meets specific grantmaking priorities and supports the foundation's guiding principles."

**Other totals you may have seen.** All three come from the same list. $283 million is news outlets only, 97 of them. $383 million is news outlets and journalism organizations, on the list of December 1, 2026. $574 million is all 184 media organizations, with film and campaign producers.

Every grant with its line: [tables/grants.tsv](tables/grants.tsv). The counts: [piles.tsv](tables/piles.tsv), [years.tsv](tables/years.tsv), [known_names.tsv](tables/known_names.tsv), [other_readings.tsv](tables/other_readings.tsv), [whole_list.tsv](tables/whole_list.tsv).

## Sources
- Gates Foundation, Committed Grants, the download of the whole list, updated December 15, 2026: https://www.gatesfoundation.org/about/committed-grants
- Gates Foundation, Glossary of Terms, the entry "Grant": https://www.gatesfoundation.org/about/policies-and-resources/glossary-of-terms
- NPR Ed, July 25, 2014: https://www.npr.org/sections/ed/2014/07/25/334036514/thanks-for-your-support-well-take-it-from-here
- Which grantees are news outlets: https://github.com/kevinnbass/gates-foundation-media-grants

Hashes and dates: [sources.tsv](sources.tsv).

## How to check
```sh
python3 -IB build/build.py --check
python3 -IB build/build.py --check --list gates-committed-grants-download.csv
sha256sum -c MANIFEST.sha256
```

The last line of a check is `check: PASS`. The second command compares every row with the foundation's own download. The foundation replaces that file over time, and the numbers can then differ. `python3 -IB build/build.py` draws the card (needs Pillow).

To see it yourself, search the foundation's list for "National Public Radio" and read the purpose of each grant.

How it was sorted: a line with "general operating" is general support. A reader went through every other line. It names a subject, or it doesn't, or the money is for something else: a building, broadcast equipment, an award, a festival, training. A second count by words alone gives 27, 224 and 33 grants, and 3.8, 86.5 and 9.7 cents.

## What speaks against a big reading
- The list doesn't say who proposed a subject. NPR may have asked for money for a health desk itself. The count shows which subjects got paid for, not whose idea they were.
- The foundation gives this way to everybody. On its whole list of 42,864 grants, 3,333 are general operating support, and that's also 3.8 cents of every dollar.
- No line asks for favorable coverage of Bill Gates or of the foundation, and none says that a story was changed. The nearest is a grant to The Guardian of August 2023, $4,300,000, to continue its global development section "and to continue its positive influence on priority audiences on key foundation strategic topics".
- An education paper that gets money for education is still free to run its paper. Ten such outlets have $32.3 million of the money with a subject. Without them the gap gets wider, 66 to 1.
- Ten more lines are vague enough to pass for free money. With them it is 14 to 1.

More: [LIMITS.md](LIMITS.md).
