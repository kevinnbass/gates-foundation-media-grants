"""Recounts the page. python3 -I build/count.py : counts tables/grants_counted.tsv and compares it with tables/all_52.tsv and README.md.
With --papers FOLDER it also counts everything again from the foundation's own list (gates_committed_download.csv in FOLDER).
With --write --papers FOLDER it writes the two tables. It ends with an error on a changed number."""
import csv, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent.parent
A = sys.argv[1:]
IHME = 'OPP48046 INV-008166 INV-100191'.split()   # core grants; the others name the institute or its study
IH = re.compile(r'health metrics|\bIHME\b|global burden of disease', re.I)
IHX = {'INV-010294', 'INV-008959', 'INV-002166', 'INV-005218', 'INV-022952', 'INV-026971', 'INV-024910', 'INV-045910', 'INV-047286', 'INV-049646', 'INV-050441', 'INV-063994', 'INV-064087', 'INV-071859', 'INV-079617', 'INV-089255', 'INV-086216', 'INV-089048', 'INV-091068', 'INV-097177', 'OPP43650_01'} | set(IHME)
# no, group, name, name on the card, mark, names of grantees on the list (a pattern), what decides
F, N, U = 'grant', 'none', 'unclear'
G = ['Measures, teaches or regulates health', 'Think tanks', 'Charity raters', 'Evaluators of Gavi and the Global Fund', 'News and fact checks', 'Journals and publishers', 'By law']
J = [
(1, 0, 'World Health Organization', 'WHO', F, r'^world health organi[sz]ation', 'grants to the organization and its offices'),
(2, 0, 'Institute for Health Metrics and Evaluation, which estimates the deaths of the world', 'IHME (counts deaths)', F, 'IHME', 'the first grant is "to create the Health Metrics and Evaluation Institute at the University of Washington" (OPP48046); most of the money stands under the university'),
(3, 0, 'Centers for Disease Control and Prevention, with the CDC Foundation', 'CDC', F, r'^cdc foundation|^centers for disease control', '16 grants to the agency, 86 to the foundation that Congress set up for it'),
(4, 0, 'National Institutes of Health, with their foundation', 'NIH', F, r'^national institutes of health|foundation for the national institutes|^national (cancer|human genome|heart, lung).*|^national institute of (allergy|child|environ|general|neuro|diab|aging)|^national institute on (aging|drug|alc)|^national institute of biomedical imaging|^national library of medicine$|fogarty|eunice kennedy', 'grants to institutes and to the foundation that Congress set up for them'),
(5, 0, 'Food and Drug Administration, with the Reagan-Udall Foundation', 'FDA', F, r'^u\.?s\.? food|center for biologics evaluation and research|reagan.?udall', '4 grants to the agency and its Center for Biologics, 3 to the foundation that Congress set up for it'),
(6, 0, 'Cochrane', 'Cochrane (reviews)', F, r'cochrane', 'one grant'),
(7, 0, 'Johns Hopkins Bloomberg School of Public Health', 'Johns Hopkins', F, r'johns hopkins.*bloomberg', 'the school stands on the list by name'),
(8, 0, 'Emory, Rollins School of Public Health', 'Emory', F, r'^emory univ', 'grants to the university; OPP1041989 ($1,095,358) is for "enabling Emory University\'s Rollins School of Public Health to increase the cohort of Foege Fellows"'),
(9, 0, 'North Carolina, Gillings School of Global Public Health', 'North Carolina', F, r'gillings', 'the list names the Water Institute at the Gillings School'),
(10, 0, 'Harvard T.H. Chan School of Public Health', 'Harvard', F, r'chan school', 'the school stands on the list by name'),
(11, 0, 'Columbia, Mailman School of Public Health', 'Columbia', F, r'mailman', 'the school stands on the list by name; OPP42950 to the university ($10,000,000, June 2006) is "to support the Mailman School of Public Health Building Campaign"'),
(12, 0, 'Berkeley School of Public Health', 'Berkeley', F, r'university of california,? berkeley', 'grants to the university; the school\'s own page says that a laboratory there received "an $800,000 grant from the Bill & Melinda Gates Foundation"'),
(13, 0, 'UCLA Fielding School of Public Health', 'UCLA', F, r'california,? los angeles', 'grants to the university; the school\'s own list of its grants for 2020-21 has "Bill and Melinda Gates Foundation, $950,000 for two years"'),
(14, 0, 'University of Washington School of Public Health', 'Univ. of Washington', F, r'^university of washington( foundation)?$', 'grants to the university and its foundation; $20,000,000 of November 2005 (INV-010351) created the Department of Global Health, which the schools of medicine and of public health run together'),
(15, 0, 'Boston University School of Public Health', 'Boston University', F, r'^boston univ.*global health', 'grants to the Center for Global Health and Development, whose address on the list is sph.bu.edu'),
(16, 0, 'University of Michigan School of Public Health', 'Michigan', U, r'^university of michigan', 'grants to the university; no purpose names the school'),
(17, 1, 'Center for Strategic and International Studies', 'CSIS', F, r'^center for strategic (&|and) int', 'by name'),
(18, 1, 'Brookings Institution', 'Brookings', F, r'^brookings inst', 'by name'),
(19, 1, 'RAND Corporation', 'RAND', F, r'^rand corp', 'by name'),
(20, 1, 'Council on Foreign Relations', 'Council on Foreign Rel.', F, r'^council on foreign', 'by name'),
(21, 1, 'National Bureau of Economic Research', 'NBER', F, r'^national bureau of economic', 'by name'),
(22, 1, 'Urban Institute', 'Urban Institute', F, r'^urban institute', 'by name'),
(23, 1, 'American Enterprise Institute', 'American Enterprise Inst.', F, r'^american enterprise', 'by name'),
(24, 1, 'Center for Global Development', 'Ctr. Global Development', F, r'^center for global development', 'by name'),
(25, 1, 'Wilson Center', 'Wilson Center', F, r'^woodrow wilson international', 'by its full name, Woodrow Wilson International Center for Scholars'),
(26, 1, 'Cato Institute', 'Cato Institute', N, r'\bcato inst', 'no grant; the foundation\'s tax returns for 2015 and 2016 show $1,500 as matches of employees\' gifts'),
(27, 1, 'Kaiser Permanente Institute for Health Policy', 'Kaiser Permanente', N, r'kaiser permanente|kaiser foundation (hosp|health plan|research)', 'no grant; the Henry J. Kaiser Family Foundation, which has 12, is a different body'),
(28, 2, 'Charity Navigator', 'Charity Navigator', F, r'^charity navigator', 'by name; INV-010454 is for its rating system'),
(29, 2, 'Candid, with GuideStar', 'Candid (GuideStar)', F, r'^candid$|^guidestar usa', 'by name, with the grants to GuideStar before the merger'),
(30, 2, 'Center for Effective Philanthropy', 'Effective Philanthropy', F, r'^center for effective phil', 'by name'),
(31, 2, 'GiveWell', 'GiveWell', N, r'givewell|clear fund', 'no grant, under GiveWell or its old name, The Clear Fund; the foundation\'s tax returns for 2015 and 2016 show $3,540 as matches of employees\' gifts'),
(32, 3, 'Abt Global, formerly Abt Associates', 'Abt Global', F, r'^abt\b', 'by name, all after its evaluation of Gavi of 2008'),
(33, 3, 'Cambridge Economic Policy Associates', 'Cambridge Economic', N, r'cambridge economic|\bCEPA\b', 'no grant; Gavi and the Global Fund, which hired it, have Gates money'),
(34, 3, 'Euro Health Group', 'Euro Health Group', N, r'euro ?health group', 'no grant; Gavi and the Global Fund, which hired it, have Gates money'),
(35, 4, 'BBC, with BBC Media Action', 'BBC', F, r'^british broadcasting|^bbc', '3 grants to the BBC, 20 to its charity'),
(36, 4, 'CNN', 'CNN', F, r'^cnn', 'one grant'),
(37, 4, 'The Guardian', 'The Guardian', F, r'^guardian news|^theguardian', 'grants to the company and to theguardian.org'),
(38, 4, 'NBC News', 'NBC News', F, r'^nbcuniversal', 'grants to NBCUniversal for NBC\'s Education Nation'),
(39, 4, 'The Associated Press', 'Associated Press', F, r'^the associated press', 'one grant'),
(40, 4, 'The New York Times', 'New York Times', N, r'^(the )?new york times (co|news)', 'no grant to the newspaper; its charity fund had $1,000,000 in September 2001 for families of the victims of September 11'),
(41, 4, 'Fox News', 'Fox News', N, r'^fox (news|corp|tele)', 'no grant'),
(42, 4, 'Daily Mail', 'Daily Mail', N, r'daily mail|dmg media|associated newspapers', 'no grant'),
(43, 4, 'People', 'People', N, r'^people( inc|\.com| mag)|dotdash|meredith corp', 'no grant'),
(44, 4, 'CNBC', 'CNBC', U, r'^nbcuniversal', 'grants to NBCUniversal, its parent then, for NBC\'s Education Nation; none names CNBC'),
(45, 4, 'International Fact-Checking Network', 'Fact-Checking Network', U, r'^the poynter', 'one grant to the Poynter Institute, its home; the purpose does not name the network'),
(46, 5, "The BMJ's publisher, BMJ Publishing Group", "The BMJ's publisher", F, r'^bmj\b', 'one grant to the publisher; its purpose names "BMJ outlets" and not the journal'),
(47, 5, 'The Lancet', 'The Lancet', N, r'^the lancet|elsevier|\brelx\b', 'no grant to the journal or its publisher; 22 grants to other bodies, $21,032,598, name The Lancet in their purpose'),
(48, 5, 'New England Journal of Medicine', 'New England Journal', N, r'new england journal|\bnejm\b|^massachusetts medical soc', 'no grant'),
(49, 5, 'JAMA', 'JAMA', N, r'\bjama\b|^american medical assoc', 'no grant'),
(50, 6, 'Internal Revenue Service', 'IRS', N, r'internal revenue', 'no grant'),
(51, 6, 'Attorney General of Washington State', 'Washington State AG', N, r'attorney.? general', 'no grant to this office; other offices of the state have grants'),
(52, 6, 'Government Accountability Office', 'GAO', N, r'accountability office', 'no grant; it audits federal programs'),
]
VIA = {8, 12, 13, 14, 15, 38, 46}   # have the grant through a university, parent company or publisher
def money(x): return int(float(x))
def rows_from_list(folder):
    with open(Path(folder)/'gates_committed_download.csv', encoding='utf-8-sig') as f:
        next(f)
        R = list(csv.DictReader(f))
    assert any(r['GRANTEE'] == 'PATH' for r in R), 'control'
    out = []
    for no, g, name, short, mark, pat, why in J:
        for r in R:
            hit = (r['GRANT ID'] in IHX or re.search(r'^institute for health metrics', r['GRANTEE'], re.I)) if pat == 'IHME' else re.search(pat, r['GRANTEE'], re.I)
            if hit:
                assert mark != N, (name, r)
                out.append([no, r['GRANT ID'], r['DATE COMMITTED'], money(r['AMOUNT COMMITTED']), r['GRANTEE'], ' '.join(r['PURPOSE'].split())])
    return len(R), sorted(out, key=lambda x: (x[0], x[2], x[1], x[3]))
def table(rows):
    T = []
    for no, g, name, short, mark, pat, why in J:
        v = [r for r in rows if int(r[0]) == no]
        n = max(v, key=lambda r: (r[2], int(r[3]))) if v else None
        T.append([no, G[g], name, mark, len(v), sum(int(r[3]) for r in v), min(r[2] for r in v)[:4] if v else '', n[2][:4] if v else '', n[5] if v else '', n[1] if v else '', why])
    return T
HT = 'no group body mark grants committed_usd first_year latest_year latest_purpose latest_grant_id what_decides'.split()
HG = 'no grant_id month committed_usd grantee purpose'.split()
def read(n):
    with open(H/'tables'/n, encoding='utf-8') as f: return list(csv.reader(f, delimiter='\t'))[1:]
def write(n, h, rows):
    with open(H/'tables'/n, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(h); w.writerows(rows)
S = lambda rows: [[str(c) for c in r] for r in rows]
if __name__ == '__main__':
    bad = []
    if '--papers' in A:
        total, L = rows_from_list(A[A.index('--papers')+1])
        if total != 42864: bad.append(f'the list has {total} grants, not 42,864')
        if '--write' in A:
            write('grants_counted.tsv', HG, L); write('all_52.tsv', HT, table(L))
        if S(L) != read('grants_counted.tsv'): bad.append('grants_counted.tsv differs from the list')
    T = table(read('grants_counted.tsv'))
    if S(T) != read('all_52.tsv'): bad.append('all_52.tsv differs from the grants')
    m = lambda k, s=T: sum(r[3] == k for r in s)
    for r in T:
        if (r[3] == N) != (r[4] == 0): bad.append(f'mark and grants differ: {r[2]}')
    if (len(T), m(F), m(N), m(U)) != (52, 34, 15, 3): bad.append(f'sum {len(T)} {m(F)} {m(N)} {m(U)}')
    h = [r for r in T if r[1] == G[0]]
    if (len(h), m(F, h)) != (16, 15): bad.append('health group')
    via = sum(r[0] in VIA and r[3] == F for r in T)
    for g in G: print(f'{g}: {m(F, [r for r in T if r[1] == g])} of {sum(r[1] == g for r in T)}')
    print(f'all: {m(F)} with a grant, {m(N)} none, {m(U)} unclear, {len(T)} in all')
    if (H/'README.md').exists():
        t = (H/'README.md').read_text(encoding='utf-8')
        for s in (f'{m(F)-via} of the {m(F)} stand on the list in their own name', f'{via} have the grant through a university'):
            if s not in t: bad.append(f'README: {s}')
        for r in T:
            if r[4] and f'| {r[4]} | ${r[5]:,} | {r[6]} | {r[7]} |' not in t: bad.append(f'README row: {r[2]}')
    print('\n'.join(['FAILED: '+b for b in bad]) or 'ok')
    sys.exit(bool(bad))
