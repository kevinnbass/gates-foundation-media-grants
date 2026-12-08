#!/usr/bin/env python3
"""Rebuild and compare this figure (GR6). Run from the repository root:
  python3 -I -B figures/GR6-who-joined-when/reproduce_figure.py --out <new folder> [--render] [--self-test]
Steps: (1) derive.py recounts the four tables, facts.tsv and rows.tsv from data/committed/; each must equal this folder's copy byte
for byte (input/tables/, facts.tsv, rows.tsv). (2) Every fact record.tsv cites (column fields) must equal the fact recounted in step 1,
and every number printed in a text of record.tsv must be a cited fact's value, a year in its path, a cited list's length, or a number
of column fixed (with its reason). (3) build/build.py joined --page-only writes the page; its SHA-256 must equal expected/page.sha256
and its elements table elements.tsv. With --render: the picture is rendered (Playwright for Python; its own browser unless the
environment variable POSTED_CHROMIUM names an executable) into <new folder>/render/ and must have the size of figure.png and a grey
correlation at 64 x 64 of at least 0.99 with it; whether the bytes are the same is printed. With --self-test: each planted fault of
SELF_TESTS is made in a copy of data/committed/ and derive.py is run on the copy; a fault counts as caught only when derive.py ran
and at least one fact record.tsv cites (a number or name the figure prints) differs; a step that stops with an error is a FAIL.
Writes into <new folder>, which must not exist; with --render the browser also uses a temporary folder of its own, removed when it
closes. Last line: REPRODUCED (exit 0) or NOT REPRODUCED (exit 1)."""
import argparse, csv, filecmp, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE / 'build'))
import figfacts as F  # noqa: E402

SELF_TESTS = [
    "one organisation's first media grant dated one year earlier in a copy of data/committed/ (the first organisation, in grant_spans.tsv's order, whose first grant is dated after 1997)",
]

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--render', action='store_true')
ap.add_argument('--self-test', action='store_true')
a = ap.parse_args()
OUT = Path(a.out).resolve()
if OUT.exists():
    print(f'FAIL | the output folder {a.out} exists: name a new one')
    print('NOT REPRODUCED')
    sys.exit(1)
OUT.mkdir(parents=True)
ok = True


def report(label, passed):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'} | {label}")


def run(args):
    r = subprocess.run([sys.executable, '-I', '-B', *map(str, args)], cwd=ROOT, capture_output=True, text=True)
    for line in (r.stdout + r.stderr).splitlines()[-3:]:
        print('    ' + line)
    return r.returncode == 0


def same(new, held):
    return Path(new).exists() and filecmp.cmp(new, held, shallow=False)


def nums(s):
    return [x.replace(',', '') for x in re.findall(r'\d[\d,]*', s)]


with open(HERE / 'record.tsv', encoding='utf-8', newline='') as fh:
    rec = list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def cited_differences(D):
    """Record rows whose cited facts differ from the facts D holds."""
    bad = []
    for r in rec:
        for p, v in json.loads(r['fields']):
            try:
                got = F.get(D, p)
            except (KeyError, IndexError):
                got = '(no such fact)'
            if json.dumps(got) != json.dumps(v):
                bad.append(f"{r['id']}: {p} is {v!r} in record.tsv, {got!r} recounted")
    return bad


# (1) the recount
report('derive.py ran', run([HERE / 'derive.py', '--out', OUT / 'derived']))
for n in F.NAMES:
    report(f'input/tables/{n} recounted byte for byte', same(OUT / 'derived' / 'tables' / n, HERE / 'input' / 'tables' / n))
for n in ('facts.tsv', 'rows.tsv'):
    report(f'{n} recounted byte for byte', same(OUT / 'derived' / n, HERE / n))
# (2) the record bound to the recount (when derive.py stopped, every cited fact counts as differing)
try:
    D = F.derive(F.load(OUT / 'derived' / 'tables'))
except (OSError, KeyError, ValueError, IndexError) as ex:
    print(f'    the recount could not be read ({type(ex).__name__})')
    D = {}
bad_f, bad_n = cited_differences(D), []
for r in rec:
    have = set()
    for p, v in json.loads(r['fields']):
        have |= set(nums(json.dumps(v))) | set(nums(p))
        if isinstance(v, list):
            have.add(str(len(v)))
    have |= {x.split(':')[0].strip() for x in r['fixed'].split(' ; ') if x}
    bad_n += [f"{r['id']}: {n} in {r['text'][:60]!r}" for n in nums(r['text']) if n not in have]
for b in (bad_f + bad_n)[:12]:
    print('    ' + b)
report(f'record.tsv: every cited fact of its {len(rec)} rows equals the recount ({len(bad_f)} differ)', not bad_f)
report(f'record.tsv: every printed number is a cited fact or a fixed number ({len(bad_n)} not)', not bad_n)
# (3) the page
report('build/build.py joined --page-only ran', run([HERE / 'build' / 'build.py', 'joined', '--out', OUT / 'page', '--page-only']))
want = (HERE / 'expected' / 'page.sha256').read_text(encoding='utf-8').split()[0]
got = hashlib.sha256((OUT / 'page' / 'figure.html').read_bytes()).hexdigest() if (OUT / 'page' / 'figure.html').exists() else ''
report(f'page figure.html SHA-256 {got[:16]} equals expected/page.sha256', got == want)
report('elements.tsv equals the elements table held here', same(OUT / 'page' / 'elements.tsv', HERE / 'elements.tsv'))
if a.render:
    from PIL import Image, ImageChops, ImageStat
    report('build.py rendered the picture', run([HERE / 'build' / 'build.py', 'joined', '--out', OUT / 'render']))
    if (OUT / 'render' / 'figure.png').exists():
        x, y = Image.open(OUT / 'render' / 'figure.png').convert('RGB'), Image.open(HERE / 'figure.png').convert('RGB')
        report(f'rendered picture has the size of figure.png {y.size}', x.size == y.size)
        if x.size == y.size:
            mad = sum(ImageStat.Stat(ImageChops.difference(x, y)).mean) / 3
            gx, gy = (list(im.convert('L').resize((64, 64), Image.BILINEAR).getdata()) for im in (x, y))
            mx, my = sum(gx) / len(gx), sum(gy) / len(gy)
            cov = sum((p - mx) * (q - my) for p, q in zip(gx, gy))
            corr = cov / ((sum((p - mx) ** 2 for p in gx) * sum((q - my) ** 2 for q in gy)) ** 0.5)
            same_bytes = (OUT / 'render' / 'figure.png').read_bytes() == (HERE / 'figure.png').read_bytes()
            print(f'    byte-identical: {"yes" if same_bytes else "no"}; mean difference per channel {mad:.3f} of 255; grey correlation at 64 x 64 {corr:.5f}')
            report('rendered picture: grey correlation at 64 x 64 with figure.png at least 0.99', corr >= 0.99)


def plant(i, data):
    """Makes planted fault i of SELF_TESTS in the copy of data/committed/ at data; returns the grant id changed."""
    p = data / 'grants_committed.tsv'
    lines = p.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    spans = list(csv.DictReader(open(HERE / 'input' / 'tables' / 'grant_spans.tsv', encoding='utf-8', newline=''), delimiter='\t'))
    # the first organisation (table order) whose first grant year is after 1997: its first media grant dated one year earlier
    first = {}
    for s in spans:
        first.setdefault(s['organisation'], []).append(s)
    org = next(o for o, v in first.items() if min(x['first_month'] for x in v)[:4] > '1997')
    gid = min(first[org], key=lambda x: (x['first_month'], x['grant_id']))['grant_id']
    k = next(i for i, l in enumerate(lines[1:], 1) if l and l.split('\t')[0] == gid)
    cells = lines[k].split('\t')
    cells[head.index('date')] = f"{int(cells[head.index('date')][:4]) - 1}{cells[head.index('date')][4:]}"
    cells[head.index('year')] = cells[head.index('date')][:4]
    lines[k] = '\t'.join(cells)
    p.write_text('\n'.join(lines), encoding='utf-8')
    return gid


if a.self_test:
    for i, what in enumerate(SELF_TESTS):
        data = OUT / f'selftest{i + 1}_data'
        shutil.copytree(ROOT / 'data' / 'committed', data, copy_function=shutil.copyfile)  # contents only: a read-only checkout gives a writable copy
        try:
            gid = plant(i, data)
        except Exception as ex:  # a fault that cannot be planted is a FAIL, never a fault caught
            report(f'self-test {i + 1} ({what}): the fault could not be planted ({type(ex).__name__}): not counted as caught', False)
            continue
        ran = run([HERE / 'derive.py', '--out', OUT / f'selftest{i + 1}', '--data', data])
        diff = cited_differences(F.derive(F.load(OUT / f'selftest{i + 1}' / 'tables'))) if ran else []
        report(f'self-test {i + 1} ({what}): ' + (f'derive.py ran; {len(diff)} cited facts the figure prints differ' if ran else 'derive.py stopped with an error: not counted as caught'),
               ran and bool(diff))
print('REPRODUCED' if ok else 'NOT REPRODUCED')
sys.exit(0 if ok else 1)
