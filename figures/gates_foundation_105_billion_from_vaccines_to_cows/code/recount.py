"""python3 -I code/recount.py out   counts every number on the picture a second way: own reader of the CSV (no csv module), words compared as tokens or substrings (no regex of make_tables.py), and holds it against ELEMENTS and the tables. --plant adds false rows in memory."""
import json, sys
from pathlib import Path
O = Path(sys.argv[1]); t = (O / 'papers/gates-committed-grants-download.csv').read_bytes().decode('utf-8-sig'); t = t[t.index('\n') + 1:]
def read(t):
    rows, row, cell, q, i = [], [], [], False, 0
    while i < len(t):
        c = t[i]
        if q:
            if c == '"':
                if t[i + 1:i + 2] == '"': cell.append('"'); i += 1
                else: q = False
            else: cell.append(c)
        elif c == '"': q = True
        elif c == ',': row.append(''.join(cell)); cell = []
        elif c == '\n': row.append(''.join(cell).rstrip('\r')); rows.append(row); row, cell = [], []
        else: cell.append(c)
        i += 1
    if cell or row: rows.append(row + [''.join(cell)])
    return rows
R = read(t); h = R[0]; ip, iu, iy = h.index('PURPOSE'), h.index('AMOUNT COMMITTED'), h.index('DATE COMMITTED'); B = [(r[ip], int(float(r[iu] or 0)), r[iy][:4]) for r in R[1:]]
if '--plant' in sys.argv: B += [('to buy vaccines for cows', 1000, '2026'), ('to repaint the toilets of a school', 1000, '2026')]
def words(p): return ''.join(c if c.isalnum() or c == '_' else ' ' for c in p).split()
sub = lambda *k: lambda p: any(x in p.lower() for x in k)
tok = lambda *k: lambda p: any(w.lower() in k for w in words(p))
RULE = {'Vaccines': sub('vaccin'), 'Polio': sub('polio'), 'Malaria': sub('malaria'), 'HIV and AIDS': lambda p: any(w in ('HIV', 'AIDS', 'AIDs', 'Aids') for w in words(p)), 'Schools': tok('school', 'schools'), 'Farming': lambda p: tok('farm', 'farms', 'farmer', 'farmers', 'farming')(p.replace('Paul E. Farmer', '').replace('Orange Farm', '')), 'Family planning': sub('family planning', 'contracept'), 'Scholarships': tok('scholarship', 'scholarships'), 'Public libraries': sub('public library', 'public libraries'), 'Cows and cattle': tok('cow', 'cows', 'cattle'), 'Toilets': sub('toilet'), 'Homelessness': sub('homeless')}
bad = 0; P = json.loads((O / 'SPEC.json').read_text())['pictures'][0]
def shown(v): return f'${v / 1e9:.1f} billion' if v >= 1e9 else f'${v / 1e6:.0f} million'
for r in P['rows']:
    n = r['label'].split(':')[0]
    H = [b for b in B if RULE[n](b[0])]
    s = sum(b[1] for b in H); l = f'{n}: {len(H):,} grants'; ok = l == r['label'] and shown(s) == r['shown']; bad += not ok; print('OK ' if ok else 'BAD', l, s, shown(s), '| on the picture:', r['label'], r['shown'])
T = sum(b[1] for b in B); y = min(b[2] for b in B); ok = shown(T) in P['top'] and y in P['below']; bad += not ok; print('OK ' if ok else 'BAD', len(B), 'grants', T, 'since', y)
print('recount: PASS' if not bad else f'recount: FAIL {bad}'); sys.exit(bool(bad))
