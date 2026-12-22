# The rules behind the card

- Every sum is money committed, as the foundation's own list prints it. All 15 grants with their purposes are in `tables/grants.tsv`.
- CNN: 1 grant to "CNN.com", $4,600,000. The words on the card are from grant INV-004478, $4,600,000, whose whole purpose reads: "to provide support to CNN to report on gender equality with a particular focus on least developed countries, producing journalism on the everyday inequalities endured by women and girls across the world."
- NPR: 12 grants to "National Public Radio, Inc.", $26,085,165. The words on the card are from grant INV-055779, $4,571,428, whose whole purpose reads: "to support NPR's ongoing coverage of global health and development issues and data infrastructure."
- Semafor: 2 grants to "Semafor", $6,075,000. The words on the card are from grant INV-104759, $1,375,000, whose whole purpose reads: "to convene events focused on sustainable digital financial infrastructure for Africa"
- Three dots mark where the purpose goes on before or behind the words shown. The words are always those of the newest grant.
- The three bars are the three sums on one scale. Sums under ten million have one decimal, NPR's is rounded to the million.

`build/count.py --check` adds up the table. `build/redraw.py` counts it again with the rules in `build/count_card.py`, draws the card and compares.
