# The rules behind the card

- $6 billion: sum of committed, 1 row in tables/largest_names.tsv, where grantee is "World Health Organization, all offices". Exactly $6,051,457,052.
- $6.1 billion: sum of committed, 1 row in tables/largest_names.tsv, where grantee is "World Health Organization, all offices". Exactly $6,051,457,052.
- $6.5 billion: sum of committed, 1 row in tables/largest_names.tsv, where grantee is "GAVI Alliance". Exactly $6,455,053,084.
- $4.9 billion: sum of committed, 1 row in tables/largest_names.tsv, where grantee contains "The Global Fund". Exactly $4,871,233,624.
- 730: sum of grants, 1 row in tables/largest_names.tsv, where grantee is "World Health Organization, all offices". Exactly 730.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
