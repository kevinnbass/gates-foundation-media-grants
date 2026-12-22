# The rules behind the card

- $2.5 million: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-089083". Exactly $2,509,557.
- $570,000: sum of usd, 1 row in tables/grants.tsv, where grant_id is "INV-006792". Exactly $570,000.
- $3,079,557: sum of usd, 2 rows in tables/grants.tsv. Exactly $3,079,557.
- `page/CUT.png` is a cut from Gates Foundation, grant INV-089083, https://www.gatesfoundation.org/about/committed-grants/2025/09/inv-089083. Whole lines, as an ordinary browser 760 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "showcase how ODA commitments have saved and are improving lives". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
