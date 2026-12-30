"""python3 -I code/make_tables.py out   makes out/tables from the foundation's own download (out/papers). One rule for every bar: the purpose, as the foundation prints it, names the thing."""
import csv, re, sys, hashlib
from pathlib import Path
O = Path(sys.argv[1]); P = O / 'papers/gates-committed-grants-download.csv'
f = open(P, encoding='utf-8-sig', newline=''); line = next(f); R = list(csv.DictReader(f)); usd = lambda r: int(round(float(r['AMOUNT COMMITTED'] or 0)))
# the word is there, but not the thing: a person called Farmer and a place called Orange Farm. The two grants are in tables/farming_left_out.tsv
NAMES = re.compile(r"\bPaul E\. Farmer\b|\bOrange Farm\b")
RULES = [  # subject, pattern, flags, words of the rule
 ('Vaccines', r'vaccin', re.I, '"vaccin" in any form'),
 ('Polio', r'polio', re.I, '"polio" in any form'),
 ('Malaria', r'malaria', re.I, '"malaria" in any form'),
 ('HIV and AIDS', r'\bHIV\b|\b(?:AIDS|AIDs|Aids)\b', 0, '"HIV", "AIDS", "AIDs" or "Aids" as a word of its own'),
 ('Tuberculosis', r'(?i:tubercul)|\bTB\b', 0, '"tubercul" in any form or "TB" in capitals'),
 ('Schools', r'\bschools?\b', re.I, '"school" or "schools" as a word of its own, university schools too'),
 ('Farming', r'\bfarm(?:s|ers?|ing)?\b', re.I, '"farm", "farms", "farmer", "farmers" or "farming"; without the names Paul E. Farmer (a person) and Orange Farm (a place)'),
 ('Family planning', r'family planning|contracept', re.I, '"family planning" or "contracept" in any form'),
 ('Scholarships', r'\bscholarships?\b', re.I, '"scholarship" or "scholarships"'),
 ('Tobacco', r'tobacco', re.I, '"tobacco"'),
 ('Public libraries', r'\bpublic librar(?:y|ies)\b', re.I, '"public library" or "public libraries"'),
 ('Cows and cattle', r'\b(?:cows?|cattle)\b', re.I, '"cow", "cows" or "cattle"'),
 ('Toilets', r'toilet', re.I, '"toilet" in any form'),
 ('Homelessness', r'homeless', re.I, '"homeless" in any form'),
]
def hit(name, pat, fl, p): return bool(re.search(pat, NAMES.sub(' ', p) if name == 'Farming' else p, fl))
c = lambda x: re.sub(r'\s+', ' ', str(x)).strip()
W = lambda n, h, X: (O / 'tables' / n).write_text('\n'.join('\t'.join(map(c, r)) for r in [h] + X) + '\n', encoding='utf-8')
G, S, Q = [], [], []
for name, pat, fl, words in RULES:
    H = sorted((r for r in R if hit(name, pat, fl, r['PURPOSE'])), key=lambda r: (-usd(r), r['GRANT ID'])); y = sorted(r['DATE COMMITTED'][:4] for r in H)
    G += [[name, r['DATE COMMITTED'], r['GRANT ID'], usd(r), r['GRANTEE'], r['PURPOSE']] for r in H]; S.append([name, len(H), sum(map(usd, H)), y[0], y[-1], words])
W('grants_by_subject.tsv', ['subject', 'month', 'grant_id', 'usd_committed', 'grantee', 'purpose'], G); S.sort(key=lambda r: -r[2]); W('subjects.tsv', ['subject', 'grants', 'usd_committed', 'first_year', 'last_year', 'rule'], S)
W('whole_list.tsv', ['what', 'grants', 'usd_committed', 'first_year', 'last_year', 'line_on_top_of_the_list'], [['every grant on the list', len(R), sum(map(usd, R)), min(r['DATE COMMITTED'][:4] for r in R), max(r['DATE COMMITTED'][:4] for r in R), line.strip().strip('"')]])
left = [r for r in R if re.search(RULES[6][1], r['PURPOSE'], re.I) and not hit('Farming', RULES[6][1], re.I, r['PURPOSE'])]; W('farming_left_out.tsv', ['month', 'grant_id', 'usd_committed', 'grantee', 'purpose'], [[r['DATE COMMITTED'], r['GRANT ID'], usd(r), r['GRANTEE'], r['PURPOSE']] for r in left])
print(hashlib.sha256(P.read_bytes()).hexdigest()); [print(*s, sep=' | ') for s in S]; print((O / 'tables/whole_list.tsv').read_text()); print('farming left out', len(left), sum(map(usd, left)))
