"""python3 -IB build/build.py              counts tables/grants.tsv, writes the other tables and draws CARD.png (needs Pillow)
python3 -IB build/build.py --check      counts again, compares the tables and looks for each number in README.md, ALT.txt and LIMITS.md; last line: check: PASS
python3 -IB build/build.py --check --list FILE   also compares every grant with the foundation's own download"""
import csv, io, os, re, sys, collections
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + '/tables/'
KNOWN = ['NPR','The Guardian','The Telegraph','Le Monde','GBH (WGBH)','Semafor','Univision','El País','Der Spiegel','WETA (producer of PBS NewsHour)','CNN','NBCUniversal (NBC News)','BBC','Foreign Policy (The Slate Group)','Financial Times','Associated Press','The Economist Group','The Atlantic','The Independent']
EDU = ['Education Week','EdSource','EdSurge','The 74','Civic News Company (Chalkbeat)','Inside Higher Ed','Open Campus','EducationNC','Learning Matters','The Chronicle of Higher Education']
# ten lines that are close to free money, and an eleventh that is as vague
VAGUE = ['OPP53250','INV-024123','INV-034441','INV-002504','INV-034584','INV-059724','INV-003403','INV-009664','INV-009439','INV-001422']; ELEVENTH = 'OPP1064857'
# read the other way: "other" lines that do name a subject, and subject lines that name none
TO_SUBJECT = ['OPP1025659','OPP1069673','OPP1052031','INV-009753','OPP1182339']; TO_OTHER = ['OPP1184480','OPP1169573']
# the second way: no reader, only words
WORDS = re.compile(r"health|disease|vaccin|HIV|sanitation|develop(?:ing (?:world|countr|nation)|ment(?:al)? (?:issue|research|policy|challenge|problem|funding|goal|coverage|and|in\b)|ment$)|global (?:issue|citizenship|development)|gender|women|education|school|student|colleg|teach|math|literacy|K-12|Common Core|personalized learning|digital learning|postsecondary|graduation|humanitarian|foreign aid|international aid|financial|econom|poverty|poor|social divides|homeless|childcare|demograph|nonprofit sector|social change|foundation’s priorities|survival|edtech", re.I)
def tsv(rows):
    b = io.StringIO(); csv.writer(b, delimiter='\t', lineterminator='\n').writerows(rows); return b.getvalue()
R = list(csv.DictReader(open(T + 'grants.tsv', encoding='utf-8'), delimiter='\t')); ID = {r['grant_id']: r for r in R}
usd = lambda a: sum(int(r['amount_usd']) for r in a)
pile = lambda k: [r for r in R if r['pile'] == k]
def words(r):
    p = r['purpose']; return 'free' if 'general operating' in p.lower() else 'subject' if WORDS.search(p) else 'other'
ALL, FREE, SUBJ, OTHER = usd(R), usd(pile('free')), usd(pile('subject')), usd(pile('other'))
cents = lambda x: f'{100 * x / ALL:.1f}'
piles = [['pile', 'grants', 'amount_usd', 'cents_of_every_dollar']]
for k in ('free', 'subject', 'other'): piles.append([k, len(pile(k)), usd(pile(k)), cents(usd(pile(k)))])
piles.append(['all', len(R), ALL, '100.0'])
for k in ('health and development', 'education', 'both', 'other'):
    a = [r for r in R if r['field'] == k]; piles.append(['subject: ' + k, len(a), usd(a), cents(usd(a))])
for k in ('free', 'subject', 'other'):
    a = [r for r in R if words(r) == k]; piles.append(['second way, words only: ' + k, len(a), usd(a), cents(usd(a))])
Y = collections.defaultdict(collections.Counter)
for r in R: Y[int(r['date'][:4])][r['pile']] += int(r['amount_usd'])
years = [['year', 'free', 'subject', 'other']] + [[y] + [Y[y][k] for k in ('free', 'subject', 'other')] for y in range(1998, 2027)]
known = [['outlet', 'grants', 'amount_usd', 'general_support_usd']]
for n in KNOWN:
    a = [r for r in R if r['outlet'] == n]; known.append([n, len(a), usd(a), usd([r for r in a if r['pile'] == 'free'])])
known.append(['all 19'] + [sum(x[i] for x in known[1:]) for i in (1, 2, 3)])
v = [ID[i] for i in VAGUE]; v11 = v + [ID[ELEVENTH]]
s2 = SUBJ + usd([ID[i] for i in TO_SUBJECT]) - usd([ID[i] for i in TO_OTHER])
es = [r for r in pile('subject') if r['outlet'] in EDU]; ef = [r for r in pile('free') if r['outlet'] in EDU]
other = [['reading', 'free_usd', 'subject_usd', 'subject_dollars_for_one_free'],
    ['as counted', FREE, SUBJ, f'{SUBJ/FREE:.1f}'],
    ['ten vague lines count as free too', FREE + usd(v), SUBJ, f'{SUBJ/(FREE+usd(v)):.1f}'],
    ['eleven vague lines count as free too', FREE + usd(v11), SUBJ, f'{SUBJ/(FREE+usd(v11)):.1f}'],
    ['seven doubtful lines sorted the other way', FREE, s2, f'{s2/FREE:.1f}'],
    ['without ten education-only outlets', FREE - usd(ef), SUBJ - usd(es), f'{(SUBJ-usd(es))/(FREE-usd(ef)):.1f}']]
OUT = {'piles.tsv': tsv(piles), 'years.tsv': tsv(years), 'known_names.tsv': tsv(known), 'other_readings.tsv': tsv(other)}
W = {r['what']: r for r in csv.DictReader(open(T + 'whole_list.tsv', encoding='utf-8'), delimiter='\t')}
npr = [r for r in R if r['outlet'] == 'NPR']; m = lambda x: f'${x/1e6:.0f} million'; ratio = f'${SUBJ/FREE:.0f}'

def check():
    bad = []
    for f, t in OUT.items():
        if open(T + f, encoding='utf-8').read() != t: bad.append(f + ' differs')
    if len(ID) != len(R): bad.append('a grant stands twice')
    if any((r['pile'] == 'free') != (words(r) == 'free') for r in R): bad.append('the two ways differ on general support')
    if sum(sum(x[1:]) for x in years[1:]) != ALL: bad.append('years do not add up')
    if not all(r['field'] in ('health and development', 'education', 'both') for r in npr): bad.append('an NPR grant names another subject')
    fm = lambda x: f'${x:,}'; k = known[-1]; w = W['general operating support']; a = W['all']
    need = {'README.md': [ratio, fm(FREE), fm(SUBJ), fm(OTHER), fm(ALL), cents(FREE) + ' cents', cents(SUBJ) + ' cents', cents(OTHER) + ' cents', f"| {len(pile('free'))} |", f"| {len(pile('subject'))} |", f"| {len(pile('other'))} |", f'| {len(R)} |', f'{k[1]} of these grants', fm(k[2]), fm(usd(npr)), f"{int(a['grants']):,}", f"{int(w['grants']):,}"],
        'ALT.txt': [ratio, m(FREE), m(SUBJ), m(OTHER), f"{len(pile('subject'))} of {len(R)}", f'{k[1]} grants', m(k[2]), m(max(sum(x[1:]) for x in years[1:]))],
        'LIMITS.md': [fm(FREE + usd(v)), fm(FREE + usd(v11)), f'{SUBJ/(FREE+usd(v)):.0f} to 1', f'{SUBJ/(FREE+usd(v11)):.0f} to 1', fm(usd(es)), fm(usd(ef)), f'{len(es)} of the {len(pile("subject"))}', f'{(SUBJ-usd(es))/(FREE-usd(ef)):.0f} to 1', f'{s2/FREE:.0f} to 1', fm(s2)] + [fm(int(r['amount_usd'])) for r in v11]}
    for f, l in need.items():
        t = open(H + '/' + f, encoding='utf-8').read(); bad += [f'{f}: {x} is missing' for x in l if x not in t]
    if '--list' in sys.argv:
        t = open(sys.argv[sys.argv.index('--list') + 1], encoding='utf-8-sig', newline='').read().split('\n', 1)[1]
        L = {g['GRANT ID']: g for g in csv.DictReader(io.StringIO(t))}; names = {r['listed_as'] for r in R}
        for r in R:
            g = L.get(r['grant_id'])
            if not g or (g['GRANTEE'], g['DATE COMMITTED'], g['AMOUNT COMMITTED'], ' '.join(g['PURPOSE'].split())) != (r['listed_as'], r['date'], r['amount_usd'], r['purpose']): bad.append('not as on the list: ' + r['grant_id'])
        bad += ['missing here: ' + i for i, g in L.items() if g['GRANTEE'] in names and i not in ID]
        s = [g for g in L.values() if 'general operat' in g['PURPOSE'].lower()]; u = lambda a: sum(int(g['AMOUNT COMMITTED']) for g in a)
        if [len(L), u(L.values()), len(s), u(s)] != [int(a['grants']), int(a['amount_usd']), int(w['grants']), int(w['amount_usd'])]: bad.append(f'whole_list.tsv differs: {len(L)} {u(L.values())} {len(s)} {u(s)}')
        print(f'compared with the list: {len(R)} grants')
    print(OUT['piles.tsv'] + OUT['other_readings.tsv']); print('check: ' + ('PASS' if not bad else 'FAIL ' + '; '.join(bad))); sys.exit(bool(bad))

def draw():
    from PIL import Image, ImageDraw, ImageFont
    PAPER, INK, INK2, MUTED, LINE, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#bdb7a8'
    WD, HT, M = 3000, 3460, 140; im = Image.new('RGB', (WD, HT), PAPER); d = ImageDraw.Draw(im); boxes = []
    def font(name, size, wt):
        f = ImageFont.truetype(H + '/build/fonts/' + name, size); val = []
        for a in f.get_variation_axes():
            n = a['name'] if isinstance(a['name'], str) else a['name'].decode()
            val.append(wt if 'eight' in n else max(a['minimum'], min(a['maximum'], size / 3)))
        f.set_variation_by_axes(val); return f
    S = lambda z, w=650: font('newsreader.woff2', z, w)
    I = lambda z, w=400: font('inter.woff2', z, w)
    def put(x, y, t, f, c, anchor='ls'):
        b = d.textbbox((x, y), t, font=f, anchor=anchor); assert b[0] >= M - 12 and b[2] <= WD - M + 12 and b[3] <= HT, ('outside', t, b)
        for q, s in boxes: assert not (b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3]), ('overlap', t, s)
        boxes.append((b, t)); d.text((x, y), t, font=f, fill=c, anchor=anchor); return b
    put(M, 170, 'GATES FOUNDATION GRANTS TO NEWS OUTLETS, 1998 TO 2026', I(72, 600), MUTED); d.rectangle((M, 212, WD - M, 215), fill=LINE)
    big = S(150); put(M, 390, f'{ratio} with a subject attached for', big, INK)
    x = M
    for t, c in (('every', INK), ('$1', ACCT), ('newsrooms could spend freely', INK)): put(x, 560, t, big, c); x += d.textlength(t + ' ', font=big)
    def claim(y, t, who, verdict):
        put(M, y, t, I(80, 600), INK); put(M, y + 96, who, I(72), MUTED); put(WD - M, y + 96, verdict, I(74, 700), INK, 'rs'); d.rectangle((M, y + 142, WD - M, y + 145), fill=LINE)
    claim(740, '“work that meets specific grantmaking priorities”', 'Gates Foundation, what it funds', f"{len(pile('subject'))} OF {len(R)} GRANTS NAME A SUBJECT")
    claim(1000, '“They don’t get to pick what stories we cover”', 'NPR, asked about its Gates money, 2014', f'ALL {len(npr)} GRANTS NAME A SUBJECT')
    # the chart: every grant a block, stacked by year
    top, base = 1410, 2860; ys = list(range(1998, 2027)); step = (WD - 2 * M) / len(ys); bw = step * .82; COL = {'free': ACC, 'subject': INK, 'other': GREY}
    G = {k: sorted([r for r in R if int(r['date'][:4]) == k], key=lambda r: ({'free': 0, 'subject': 1, 'other': 2}[r['pile']], -int(r['amount_usd']))) for k in ys}
    sc = (base - top) / max(usd(a) for a in G.values()); n = 0; area = collections.Counter(); lab = I(74)
    for i, k in enumerate(ys):
        x = M + i * step + (step - bw) / 2; yy = base
        for r in G[k]:
            h = int(r['amount_usd']) * sc; d.rectangle((x, yy - h, x + bw, yy - (3 if h > 7 else 0)), fill=COL[r['pile']]); yy -= h; n += 1; area[r['pile']] += h
        boxes.append(((x, yy, x + bw, base), f'bar {k}'))
        if yy - top < 1: put(x + bw / 2, yy - 28, f'{m(usd(G[k]))} in {k}', lab, MUTED, 'ms')
        if k in (1998, 2026): put(M if k == 1998 else WD - M, base + 92, str(k), lab, MUTED, 'ls' if k == 1998 else 'rs')
        elif k in (2005, 2010, 2015, 2020): put(x + bw / 2, base + 92, str(k), lab, MUTED, 'ms')
    assert n == len(R) and all(abs(area[k] / sc - usd(pile(k))) < 1 for k in area)
    d.rectangle((M, base, WD - M, base + 3), fill=MUTED)
    ky = 1290
    for k, a, b in (('subject', m(SUBJ), 'names a subject'), ('free', m(FREE), 'general support, to spend as they like'), ('other', m(OTHER), 'other uses, or no subject named')):
        d.rectangle((M, ky - 58, M + 62, ky + 4), fill=COL[k]); b1 = put(M + 95, ky, a, I(78, 700), ACCT if k == 'free' else INK); put(b1[2] + 28, ky, b, I(78), INK2); ky += 118
    put(M, ky, 'Each block is one grant.', lab, MUTED)
    f = base + 232; k = known[-1]; assert k[3] == 0
    put(M, f, '19 big news names, NPR, The Guardian and CNN among them:', I(86, 700), INK); b = put(M, f + 110, f'{k[1]} grants, {m(k[2])}. General support:', I(86, 700), INK); put(b[2] + 20, f + 110, '$0.', I(86, 700), ACCT)
    put(M, f + 222, 'Sources: Gates Foundation, Committed Grants (Dec. 15, 2026) and Glossary; NPR.', I(72), MUTED)
    im.save(H + '/CARD.png'); print('CARD.png', im.size, n, 'grants drawn')

if '--check' in sys.argv: check()
for f, t in OUT.items(): open(T + f, 'w', encoding='utf-8').write(t)
draw()
