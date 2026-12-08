#!/usr/bin/env python3
"""The checks of this folder that a reader can repeat. Run from the repository root:
  python3 -I -B figures/gates-whole-list/check_entry.py --out <new folder>
  python3 -I -B figures/gates-whole-list/check_entry.py --out <new folder> --self-test
Without --self-test it (1) runs derive.py into <new folder>/derive and compares facts.tsv, rows.tsv and record.tsv with this folder's,
byte for byte; (2) runs build/build.py --page-only on that record.tsv into <new folder>/page and compares the two pages' sha256 with
expected/page.sha256; (3) reads elements.tsv (the elements as the browser drew them) and requires each element's text and mark value
to be its row of record.tsv; (4) requires every number and every name of claims.tsv to stand in the text of the elements the claim
names; (5) requires every amount on the list to be a whole number of dollars, so that no amount drawn to the dollar is rounded;
(6) requires every line of input/names_printed_apart.tsv to show a tie the list prints between its two names: yes in
one_name_holds_the_other, or something other than no in one of the three columns after it (rare_words_of_the_name_in_common,
initials_of_one_name_in_the_other, website_domain_in_common). data/committed/ is read with csv quoting; this folder's tables plain.
The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1).
With --self-test it copies data/committed/ into <new folder>/self-test-root, raises one GAVI Alliance grant there by $1,000,000,
runs derive.py on the copy and requires a number the pictures print (the total of place 1) to change; and it adds to a copy of
input/names_printed_apart.tsv a line that shows no tie and requires check (6) to refuse it. The last line is then NOT REPRODUCED
(exit 1), as the repository's other self-tests end. If derive.py fails on the copy, or no printed number changes,
or the line with no tie is not refused, it prints why and ends SELF-TEST FAILED (exit 2): a crash is not counted as a fault caught.
Standard library only (Python 3.10 or newer). Writes only into <new folder>, which must not exist. Removes nothing."""
import argparse, csv, hashlib, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = ('facts.tsv', 'rows.tsv', 'record.tsv')


def tsv(p):
    """the folder's tables are plain tab-separated text: no cell is quoted; a quotation mark is part of its cell"""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def tsv_quoted(p):
    """data/committed/ is tab-separated with csv quoting (a cell with a quotation mark is quoted, its marks doubled)"""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


TIE_COLS = ('rare_words_of_the_name_in_common', 'initials_of_one_name_in_the_other', 'website_domain_in_common')


def no_tie(path):
    """-> the line numbers of input/names_printed_apart.tsv (header is line 1) whose two names show no tie the list prints"""
    return [i for i, x in enumerate(tsv(path), 2) if x['one_name_holds_the_other'] != 'yes' and all(x[c] == 'no' for c in TIE_COLS)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(args):
    return subprocess.run([sys.executable, '-I', '-B', *args], capture_output=True, text=True)


def first_diff(a, b):
    la, lb = Path(a).read_text(encoding='utf-8').split('\n'), Path(b).read_text(encoding='utf-8').split('\n')
    for i, (x, y) in enumerate(zip(la, lb), 1):
        if x != y:
            return f'line {i}: {y[:90]!r} here, {x[:90]!r} rebuilt'
    return f'{len(la)} lines rebuilt, {len(lb)} here'


def check(out):
    bad = []
    r = run([str(HERE / 'derive.py'), '--out', str(out / 'derive')])
    if r.returncode:
        print(f'tables: derive.py failed (exit {r.returncode}): {r.stderr.strip()[-200:]}')
        return False
    diff = [t for t in TABLES if (out / 'derive' / t).read_bytes() != (HERE / t).read_bytes()]
    print('tables: facts.tsv, rows.tsv and record.tsv rebuilt from data/committed/ and input/: the same bytes as this folder\'s' if not diff
          else 'tables: differ: ' + '; '.join(f'{t} ({first_diff(out / "derive" / t, HERE / t)})' for t in diff))
    bad += diff
    r = run([str(HERE / 'build' / 'build.py'), '--page-only', '--record', str(out / 'derive' / 'record.tsv'), '--out', str(out / 'page')])
    if r.returncode:
        print(f'pages: build.py failed (exit {r.returncode}): {r.stderr.strip()[-200:]}')
        return False
    want = dict(reversed(l.split('  ', 1)) for l in (HERE / 'expected' / 'page.sha256').read_text(encoding='utf-8').splitlines() if l)
    pd = [n for n in ('figure.html', 'figure_2.html') if sha(out / 'page' / n) != want.get(n)]
    print('pages: figure.html and figure_2.html have the sha256 in expected/page.sha256' if not pd else f'pages: differ from expected/page.sha256: {", ".join(pd)}')
    bad += pd
    rec = {x['id']: x for x in tsv(HERE / 'record.tsv')}
    els = tsv(HERE / 'elements.tsv')
    ed = [e['element_id'] for e in els if e['element_id'] not in rec or e['text_as_drawn'] != rec[e['element_id']]['text'] or e['mark_value'] != rec[e['element_id']]['value']]
    ed += sorted(set(rec) - {e['element_id'] for e in els})
    print(f'elements: {len(els)} elements in elements.tsv, each the text and mark value of its row of record.tsv' if not ed else f'elements: differ from record.tsv: {", ".join(ed[:8])}')
    bad += ed
    byid = {e['element_id']: e for e in els}
    cl = tsv(HERE / 'claims.tsv')
    cd = []
    for c in cl:
        ids = [i.strip() for i in c['elements'].split(';') if i.strip()]
        if any(i not in byid for i in ids):
            cd.append(f"claim {c['n']}: an element it names is not drawn")
            continue
        drawn = ' | '.join(byid[i]['text_as_drawn'] for i in ids)
        for num in re.findall(r'\$?\d[\d,]*(?:\.\d+)?%?', c['claim'].replace(', ', ' ')):
            if not re.search(r'(?<![\d,.$])' + re.escape(num) + r'(?![\d]|[,.]\d)', drawn):
                cd.append(f"claim {c['n']}: {num} is not in its elements")
        for name in [x for x in c['names'].split(';') if x.strip()]:
            if name.strip() not in c['claim'] or name.strip() not in drawn:
                cd.append(f"claim {c['n']}: name {name.strip()!r} is not in the claim and in its elements")
    print(f'claims: {len(cl)} of {len(cl)} claims: every number and every listed name stands in the elements the claim names' if not cd else 'claims: ' + '; '.join(cd[:6]))
    bad += cd
    rows = tsv_quoted(Path('data') / 'committed' / 'grants_committed.tsv')
    whole = sum(1 for x in rows if re.fullmatch(r'-?\d+', x['amount_usd']))
    print(f'whole dollars: {whole} of {len(rows)} amounts on the list are whole dollars: no amount drawn to the dollar is rounded' if whole == len(rows)
          else f'whole dollars: {len(rows) - whole} of {len(rows)} amounts are not whole dollars')
    bad += [] if whole == len(rows) else ['cents']
    ap = HERE / 'input' / 'names_printed_apart.tsv'
    nt, n_ap = no_tie(ap), len(tsv(ap))
    print(f'ties: {n_ap - len(nt)} of {n_ap} lines of input/names_printed_apart.tsv show a tie the list prints between the two names' if not nt
          else f'ties: {len(nt)} of {n_ap} lines of input/names_printed_apart.tsv show no tie: lines {", ".join(map(str, nt[:8]))}')
    bad += nt
    return not bad


def self_test(out):
    root = out / 'self-test-root'
    (root / 'data').mkdir(parents=True)
    shutil.copytree(Path('data') / 'committed', root / 'data' / 'committed', copy_function=shutil.copyfile)   # the copy is writable
    p = root / 'data' / 'committed' / 'grants_committed.tsv'
    lines = p.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    gi, ai = head.index('grantee'), head.index('amount_usd')
    for k, l in enumerate(lines[1:], 1):
        c = l.split('\t')
        if len(c) == len(head) and c[gi] == 'GAVI Alliance':
            c[ai] = str(int(c[ai]) + 1_000_000)
            lines[k] = '\t'.join(c)
            break
    p.write_text('\n'.join(lines), encoding='utf-8')
    r = run([str(HERE / 'derive.py'), '--out', str(out / 'derive-of-the-changed-copy'), '--root', str(root)])
    if r.returncode:
        print(f'self-test: derive.py failed on the changed copy (exit {r.returncode}): a crash is not counted as a fault caught')
        return 2
    new = {x['id']: x for x in tsv(out / 'derive-of-the-changed-copy' / 'record.tsv')}
    old = {x['id']: x for x in tsv(HERE / 'record.tsv')}
    if new['r1_usd']['text'] == old['r1_usd']['text']:
        print('self-test: one GAVI Alliance grant raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: no printed number changed: NOT CAUGHT')
        return 2
    print(f"self-test: one GAVI Alliance grant raised by $1,000,000 in a copy of data/committed/grants_committed.tsv: the drawn total of place 1 "
          f"(r1_usd) reads {new['r1_usd']['text']} against {old['r1_usd']['text']}: the changed copy is caught")
    # a line with no tie, added to a copy of input/names_printed_apart.tsv: check (6) must refuse it
    src = (HERE / 'input' / 'names_printed_apart.tsv').read_text(encoding='utf-8')
    head = src.split('\n')[0].split('\t')
    last = src.rstrip('\n').split('\n')[-1].split('\t')
    for c in ('one_name_holds_the_other',) + TIE_COLS:
        last[head.index(c)] = 'no'
    cp = out / 'names_printed_apart.with_a_line_with_no_tie.tsv'
    cp.write_text(src + '\t'.join(last) + '\n', encoding='utf-8')
    nt = no_tie(cp)
    n = len(src.rstrip('\n').split('\n')) + 1
    if nt != [n]:
        print(f'self-test: a line with no tie added to a copy of input/names_printed_apart.tsv (line {n}): not refused: NOT CAUGHT')
        return 2
    print(f'self-test: a line with no tie added to a copy of input/names_printed_apart.tsv (line {n}): refused by check (6)')
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='a new folder for what the checks write')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        print(f'check_entry.py: {out} exists; give a new folder (nothing is overwritten)')
        return 2
    out.mkdir(parents=True)
    if a.self_test:
        try:
            rc = self_test(out)
        except Exception as ex:   # a failure of the test itself is not a fault caught
            print(f'self-test: the self-test itself failed ({type(ex).__name__}: {ex}): not counted as a fault caught')
            rc = 2
        print('NOT REPRODUCED' if rc == 1 else 'SELF-TEST FAILED')
        return rc
    ok = check(out)
    print('REPRODUCED' if ok else 'NOT REPRODUCED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
