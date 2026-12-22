# The rules behind the card

- Every sum is money committed, as the foundation's list prints it, from 1994 to 2026. The first grant to an address in Washington or in Asia is of 1996.
- "Washington, D.C." is every grant whose grantee has the state "District of Columbia": $12,352,438,960 under 618 names as printed.
- "All of Asia" is every grant whose grantee has its address in one of 31 countries and territories, listed in `build/count.py`: $7,100,190,197.
- "Grants for Asia alone" is every grant of the whole list whose region served is Asia and no other, wherever the grantee sits: $8,285,119,357 (`tables/region_served.tsv`).
- The names are eleven of the 618, chosen because readers know them, each with the sum under exactly that name. Other spellings and related groups are not added: "The One Campaign / RED" stands apart. The list prints "Inc" behind three of them, the card leaves it out.
- "Without the World Bank and other international banks, the scholarships and the vaccine fund" takes these names off, $7,672,118,982 is left:
  - International Bank for Reconstruction and Development, $1,827,856,781
  - International Development Association, $216,744,358
  - International Finance Corporation, $53,831,584
  - International Monetary Fund, $15,155,751
  - Inter-American Development Bank, $96,706,173
  - Pan American Health Organization, $13,788,528
  - United Negro College Fund, Inc., $1,318,312,141
  - The GAVI Campaign, $1,137,924,662

- Each sum is rounded by itself, from the exact sum.

`build/count.py --check` recounts the tables. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
