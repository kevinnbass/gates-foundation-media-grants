#!/usr/bin/env python3
"""Checks claims.tsv against this folder's facts.tsv and record.tsv. Each claim names what it rests on (column rests_on_facts): a key
of facts.tsv, a key prefix (every fact under it), or record:<id> (the text of a row of record.tsv). Every number of the claim (a month
name and year read as YYYY-MM; commas ignored) must be a number of what it rests on (a fact's value, its key, the rule in its how
column, the number of facts under a prefix, or column fixed with its reason), and every capitalised word after its first must occur
in facts.tsv or record.tsv (or be the name of a month). Usage: python3 -I -B figures/<folder>/build/check_claims.py [claims.tsv]. Last line 'claims: PASS
(n claims)' (exit 0) or 'claims: FAIL (n findings)' (exit 1). Reads only."""
import csv, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
csv.field_size_limit(10**9)
cl = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'claims.tsv'
FR = list(csv.DictReader(open(HERE / 'facts.tsv', encoding='utf-8'), delimiter='\t'))
F = {r['key']: r['value'] for r in FR}
HOW = {r['key']: r['how'] for r in FR}
R = {r['id']: r['text'] for r in csv.DictReader(open(HERE / 'record.tsv', encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE)}
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
ym = lambda s: re.sub(r'\b(' + '|'.join(MON) + r') (\d{4})\b', lambda m: f'{m.group(2)}-{MON.index(m.group(1)) + 1:02d}', s)
num = lambda s: {x.replace(',', '').lstrip('0') or '0' for x in re.findall(r'\d[\d,]*(?:\.\d+)?', s)}
words = set(re.findall(r"[A-Z][\w']*", ' '.join(F.values()) + ' ' + ' '.join(R.values()))) | set(MON)
bad, n = [], 0
for c in csv.DictReader(open(cl, encoding='utf-8'), delimiter='\t'):
    n += 1
    text = ''
    for k in c['rests_on_facts'].split(';'):
        if k.startswith('record:'):
            if k[7:] not in R:
                bad.append(f"claim {c['claim']}: no record row {k[7:]}")
            text += ' ' + R.get(k[7:], '')
        else:
            keys = [key for key in F if key == k or key.startswith(k + '/')]
            if not keys:
                bad.append(f"claim {c['claim']}: no fact {k}")
            # a fact's value, its key (a year in a path, a threshold in a name), the rule in its 'how', and the number of facts under a prefix
            text += ' ' + ' '.join(F[x] + ' ' + x.replace('_', ' ') + ' ' + HOW[x] for x in keys) + f' {len(keys)}'
    have = num(text) | num(ym(text)) | {x.split(':')[0].strip() for x in c.get('fixed', '').split(' ; ') if x}
    for x in sorted(num(ym(c['sentence'])) - have):
        bad.append(f"claim {c['claim']}: number {x} is not in what it rests on")
    for w in re.findall(r"[A-Z][\w']*", c['sentence'])[1:]:
        if w not in words and re.sub(r"'s?$", '', w) not in words:
            bad.append(f"claim {c['claim']}: name word {w!r} is not in facts.tsv or record.tsv")
for b in bad:
    print(b)
print(f'claims: PASS ({n} claims)' if not bad else f'claims: FAIL ({len(bad)} findings)')
sys.exit(1 if bad else 0)
