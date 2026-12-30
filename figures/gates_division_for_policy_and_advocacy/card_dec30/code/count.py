"""python3 -I count.py CARD_FOLDER LIST.csv
Makes the four tables of the card again from the Gates Foundation's own list of committed grants and holds them against CARD_FOLDER/tables.
LIST.csv: https://www.gatesfoundation.org/about/committed-grants/download , as "Updated 15 December, 2026",
sha256 5fc4ada8e8f1b258c7ce444c9db9ec2d05953672541eb523f4b6c94ddb7403ff. The foundation replaces its list over time; a later list can give other numbers."""
import csv, html, io, re, sys
from pathlib import Path
if len(sys.argv) != 3: sys.exit(__doc__)
T = Path(sys.argv[1]) / 'tables'; PHRASE = 'educational resource for members of congress'; ASPEN = 'aspen institute'
first, rest = Path(sys.argv[2]).read_text(encoding='utf-8-sig').split('\n', 1); print(first.strip())
R = list(csv.DictReader(io.StringIO(rest))); q = lambda s: ' '.join(html.unescape(s).split()); print(f'{len(R):,} grants on the list')
ID, DAY, WHO, USD, LONG, WHAT = 'GRANT ID', 'DATE COMMITTED', 'GRANTEE', 'AMOUNT COMMITTED', 'DURATION (MONTHS)', 'PURPOSE'
CONGRESS = r'congress|\bhill\b'                                                 # for the grants to the Aspen Institute
US = r"members of (the )?(u\.?s\.? )?congress\b|congressional (staff|knowledge|education|briefings|champions)|capitol hill|\bhill staff"   # for all other groups: the U.S. Congress, not a congress of doctors
by = lambda rows: sorted(rows, key=lambda r: r[DAY]); aspen = lambda r: ASPEN in r[WHO].lower()
five = by(r for r in R if PHRASE in q(r[WHAT]).lower()); assert all(aspen(r) for r in five)
year = lambda y: [int(r[USD]) for r in five if r[DAY][:4] == str(y)]
new = {
 'five_grants.tsv': [['grant_id', 'committed', 'year', 'grantee', 'usd', 'months', 'purpose']] + [[r[ID], r[DAY], r[DAY][:4], r[WHO], r[USD], r[LONG], q(r[WHAT])] for r in five],
 'by_year.tsv': [['year', 'grants', 'usd']] + [[y, len(year(y)), sum(year(y))] for y in range(2016, 2027)],
 'aspen_grants_that_name_congress.tsv': [['grant_id', 'committed', 'usd', 'months', 'on_the_chart', 'purpose']] + [[r[ID], r[DAY], r[USD], r[LONG], 'yes' if r in five else 'no', q(r[WHAT])] for r in by(r for r in R if aspen(r) and re.search(CONGRESS, q(r[WHAT]), re.I))],
 'other_groups_grants_that_name_congress.tsv': [['grant_id', 'committed', 'grantee', 'usd', 'months', 'purpose']] + [[r[ID], r[DAY], r[WHO], r[USD], r[LONG], q(r[WHAT])] for r in by(r for r in R if not aspen(r) and re.search(US, q(r[WHAT]), re.I))],
}
bad = 0
for name, rows in new.items():
    same = '\n'.join('\t'.join(map(str, r)) for r in rows) + '\n' == (T / name).read_text(encoding='utf-8'); bad += not same; print('SAME ' if same else 'OTHER', name, len(rows) - 1, 'rows')
print(f'five grants: ${sum(int(r[USD]) for r in five):,}'); print('count: DIFFERENT' if bad else 'count: PASS'); sys.exit(bool(bad))
