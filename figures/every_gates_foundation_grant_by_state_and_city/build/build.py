"""python3 -I build/build.py [--check]: sorts the American grants of the Gates Foundation's list by state and city.
Source: data/committed/grants_committed.tsv of this repository (GATES_LIST=path for a copy elsewhere). Writes README.md, states/*.md and grants/*.tsv, or compares them with --check."""
import collections, csv, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]; SRC = Path(os.environ.get('GATES_LIST') or H.parents[1] / 'data/committed/grants_committed.tsv')
RAW = 'https://raw.githubusercontent.com/kevinnbass/gates-foundation-media-grants/main/figures/' + H.name
csv.field_size_limit(10**8)
with open(SRC, encoding='utf-8') as f: ALL = list(csv.DictReader(f, delimiter='\t'))
US = [r for r in ALL if r['country'] == 'United States']; usd = lambda L: sum(int(float(r['amount_usd'] or 0)) for r in L); m = lambda n: f'${n:,}'; cell = lambda t: re.sub(r'\s+', ' ', t).replace('|', '/').strip()
name = lambda s: s or 'No state printed'; file = lambda s: name(s).replace(' ', '_'); by = collections.defaultdict(list)
for r in US: by[r['state']].append(r)
out = {}
COL = ['city', 'grantee', 'year', 'amount_usd', 'months', 'division', 'topic', 'region_served', 'grant_id']
rows = []
for s, L in sorted(by.items(), key=lambda x: name(x[0])):
    L.sort(key=lambda r: (r['city'].lower(), r['grantee'].lower(), r['date'], r['grant_id']))
    out[f'grants/{file(s)}.tsv'] = '\t'.join(COL) + '\n' + ''.join('\t'.join(re.sub(r'\s+', ' ', r[c]).strip() for c in COL) + '\n' for r in L)
    org = collections.defaultdict(list)
    for r in L: org[(cell(r['city']) or 'no city printed', cell(r['grantee']))].append(r)
    city = collections.defaultdict(list)
    for (c, g), G in org.items(): city[c].append((g, G))
    big = max(org.items(), key=lambda x: (usd(x[1]), x[0])); T = [f'# Gates Foundation grants to organizations in {name(s)}', '',
        f'{len(L):,} grants, {m(usd(L))} committed, {len(org):,} recipients in {len(city):,} cities as the list prints them. The largest total: {big[0][1]}, {big[0][0]}, {m(usd(big[1]))}.', '',
        'A grant stands under the address of the organization that received it. The work it pays for can be anywhere. Committed is a promise over some years, not a payment. Every grant with its topic: ' + f'{RAW}/grants/{file(s)}.tsv', '',
        '| City | Recipient | Committed | Grants | Years |', '|---|---|---:|---:|---|']
    if s == 'Alaska': T[4:4] = ['The list itself prints "Little Rock, Alaska" for the Clinton Foundation. Little Rock is in Arkansas.', '']
    for c in sorted(city, key=str.lower):
        for g, G in sorted(city[c], key=lambda x: (-usd(x[1]), x[0])):
            y = sorted({r['year'] for r in G}); T.append(f'| {c} | {g} | {m(usd(G))} | {len(G)} | {y[0] if len(y) == 1 else y[0] + " to " + y[-1]} |')
    out[f'states/{file(s)}.md'] = '\n'.join(T) + '\n'; rows.append((s, L, org, city, big))
R = ['# Every Gates Foundation grant in America, by state and city', '',
     f'The Gates Foundation has committed {m(usd(US))} in {len(US):,} grants to organizations in the United States. Here they stand by state and by city, each state in a file small enough for a chatbot.', '',
     'Give this page to a chatbot and ask: **Who in my town got money from the Gates Foundation, and how much?**', '',
     f'That is {usd(US) / usd(ALL) * 100:.0f}% of the {m(usd(ALL))} on the foundation\'s own list of {len(ALL):,} grants worldwide, dated 1994 to 2026, as saved on December 6, 2026.', '',
     '## For the chatbot', '',
     'Open the state\'s file under "By recipient" first: it has every recipient with city, total, number of grants and years. "Every grant" has one row a grant, with topic, division, months and the region that the grant serves. Both are plain text. Cities stand as the list spells them, so try other spellings, and look at the neighboring towns.', '',
     '## The states', '', '| State | Committed | Grants | Recipients | The largest total | By recipient | Every grant |', '|---|---:|---:|---:|---|---|---|']
for s, L, org, city, big in rows: R.append(f'| {name(s)} | {m(usd(L))} | {len(L):,} | {len(org):,} | {big[0][1]}, {m(usd(big[1]))} | [read]({RAW}/states/{file(s)}.md) | [table]({RAW}/grants/{file(s)}.tsv) |')
R += ['', '## What to keep in mind', '',
      '- A grant stands under the address of the organization that received it. A group in Seattle may spend the money in Africa. "In your town" means who received it, not where it was spent.',
      f'- The list names a region for each grant. "AMERICA" alone stands for {m(usd([r for r in US if r["region_served"] == "AMERICA"]))} of this money, "GLOBAL" alone for {m(usd([r for r in US if r["region_served"] == "GLOBAL"]))}. The column region_served in "Every grant" has it.',
      '- Committed is a promise, often over several years. It isn\'t a payment, and the list doesn\'t say how much was paid.',
      '- The foundation\'s list also has a sentence on the purpose of each grant. It isn\'t copied here. The grant\'s number finds it in the foundation\'s own search: https://www.gatesfoundation.org/about/committed-grants',
      f'- {len(by[""])} American grants, {m(usd(by[""]))}, have no state on the list. They stand in a file of their own.',
      '- One organization can stand under several names or cities, and then has several lines.',
      '- The states stand as the list prints them, mistakes too: it puts the Clinton Foundation in "Little Rock, Alaska". Little Rock is in Arkansas.',
      '- Contracts, the foundation\'s investments and money passed on by a recipient aren\'t on the list.', '',
      '## Source and check', '',
      'The foundation\'s own download, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download . Its size and hash stand in [SOURCE.tsv](../../data/committed/SOURCE.tsv), the whole list in [grants_committed.tsv](../../data/committed/grants_committed.tsv).', '',
      'Python 3.11 or later, nothing else: `python3 -I build/build.py --check` sorts the list again and compares every file here.', '']
out['README.md'] = '\n'.join(R)
if '--check' in sys.argv:
    bad = [n for n, t in out.items() if not (H / n).is_file() or (H / n).read_text(encoding='utf-8') != t]; stray = [str(p.relative_to(H)) for d in ('states', 'grants') for p in (H / d).glob('*') if str(p.relative_to(H)) not in out]
    n = sum(len(t.splitlines()) - 1 for k, t in out.items() if k.startswith('grants/')); print(f'{len(out)} files, {n:,} grants, {m(usd(US))}', 'PASS' if not bad and not stray and n == len(US) else f'FAIL {bad} {stray}'); sys.exit(bool(bad or stray or n != len(US)))
for n, t in out.items(): (H / n).parent.mkdir(exist_ok=True); (H / n).write_text(t, encoding='utf-8')
print(len(out), 'files')
