"""Rebuild and compare the seven figures under posted/ (the figures posted on X on 7 December 2026).

Run from the repository root:
  python3 -I reproduce_posted.py --figure GO1|GO3|GS5|GR4|GQ1|GR2|GR3|all [--render | --self-test | --verify-files]

For each figure: check its files against its MANIFEST.tsv and SHA256SUMS; recount every number from data/committed/ with the
figure's derive.py and compare facts.tsv, rows.tsv and the builder's values byte for byte; write the figure's page with its build
script (no browser) and compare the page's SHA-256 with expected/page.sha256; compare the text of every element of the page with
record.tsv and expected/elements.tsv, and bind every number in record.tsv to facts.tsv. With --render, also render the PNG with
Playwright's Chromium (or the executable named by POSTED_CHROMIUM) and report whether it is byte-identical or pixel-identical to the
posted picture; a render must succeed and have the posted picture's size. --self-test adds a dollar to one counted grant in a copy
of data/committed/ and expects NOT REPRODUCED. The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1)."""

import argparse
import csv
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import mkdtemp

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'posted' / 'common'))
import page_text  # noqa: E402
import record_check  # noqa: E402

# figure: folder, derived files compared byte for byte, and its pages: (page written by the builder, picture, record, elements)
FIGURES = {
    'GO1': ('posted/GO1-top-ten-news-outlets', ['facts.tsv', 'rows.tsv', 'input/values.json'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
    'GO3': ('posted/GO3-media-grants-by-year', ['facts.tsv', 'rows.tsv', 'input/values.json'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
    'GS5': ('posted/GS5-committed-since-january-2025', ['facts.tsv', 'rows.tsv', 'input/values.json'],
            [('two_panels.html', 'two_panels.png', 'record_two_panels.tsv', 'expected/elements_two_panels.tsv'),
             ('list_panel.html', 'list_panel.png', 'record_list_panel.tsv', 'expected/elements_list_panel.tsv')]),
    'GR4': ('posted/GR4-region-served-four-regions', ['facts.tsv', 'rows.tsv'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
    'GQ1': ('posted/GQ1-six-grants-in-the-foundations-own-words', ['facts.tsv', 'rows.tsv'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
    'GR2': ('posted/GR2-filed-under-global-policy-and-advocacy', ['facts.tsv', 'rows.tsv'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
    'GR3': ('posted/GR3-fifteen-largest-grants-in-the-foundations-own-words', ['facts.tsv', 'rows.tsv'],
            [('figure.html', 'figure.png', 'record.tsv', 'expected/elements.tsv')]),
}


RENDERER = '''import os
from importlib.metadata import version
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
    print(f'Chromium {b.version} through Playwright {version("playwright")}' + (f' (executable {os.environ["POSTED_CHROMIUM"]})' if os.environ.get('POSTED_CHROMIUM') else " (Playwright's own browser)"))
    b.close()
'''


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def report(label, passed):
    print(f"{'PASS' if passed else 'FAIL'} | {label}")
    return passed


def run(args, cwd):
    result = subprocess.run([sys.executable, '-I', '-B', *[str(a) for a in args]], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    for stream in (result.stdout, result.stderr):
        for line in stream.splitlines()[-6:]:
            print('  ' + line)
    return result.returncode == 0


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def verify_folder(name):
    folder = ROOT / FIGURES[name][0]
    ok = True
    for row in read_tsv(folder / 'MANIFEST.tsv'):
        p = folder / row['path']
        good = p.is_file() and digest(p) == row['sha256'] and p.stat().st_size == int(row['bytes'])
        if not good:
            ok &= report(f'{name} {row["path"]} as in MANIFEST.tsv', False)
    for line in (folder / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h, fn = line.split('  ', 1)
        ok &= report(f'{name} picture {fn} SHA-256 {h[:12]}', (folder / fn).is_file() and digest(folder / fn) == h)
    return report(f'{name} files as in MANIFEST.tsv', ok)


def rebuild(name, out, render=False, data=None):
    folder_rel, derived, pages = FIGURES[name]
    folder = ROOT / folder_rel
    out.mkdir(parents=True, exist_ok=True)
    passed = verify_folder(name)
    # 1. recount from data/committed/
    args = [folder / 'derive.py', '--out', out / 'derive'] + (['--data', data] if data else [])
    ok = run(args, ROOT)
    passed &= report(f'{name} derive.py ran', ok)
    for rel in derived:
        new = out / 'derive' / rel
        passed &= report(f'{name} {rel} recounted byte for byte', ok and new.is_file() and new.read_bytes() == (folder / rel).read_bytes())
    # 2. the page, without a browser
    ok = run([folder / 'build' / 'build.py', '--out', out / 'page', '--page-only'], ROOT)
    passed &= report(f'{name} build.py wrote the page', ok)
    expected = dict(reversed(line.split('  ', 1)) for line in (folder / 'expected' / 'page.sha256').read_text(encoding='utf-8').splitlines())
    drawn_path = folder / 'input' / 'record_as_drawn.tsv'
    value_column = lambda r: r.get('text_or_value', r.get('value', r.get('text')))   # the column name of each builder's own record
    drawn = {r['id']: value_column(r) for r in read_tsv(drawn_path)} if drawn_path.is_file() else None
    crops = folder / 'expected' / 'crops.tsv'
    if crops.is_file():   # GQ1: each page crop with its underline, compared pixel by pixel (PNG bytes can differ between Pillow versions)
        from PIL import Image
        for row in read_tsv(crops):
            q = out / 'page' / row['path']
            same = False
            if q.is_file():
                im = Image.open(q).convert('RGB')
                same = list(im.size) == [int(row['width']), int(row['height'])] and sha256(im.tobytes()).hexdigest() == row['rgb_sha256']
            passed &= report(f"{name} {row['path']} pixel-identical to expected/crops.tsv", same)
    for page, picture, record, elements in pages:
        p = out / 'page' / page
        if not p.is_file():
            passed &= report(f'{name} {page} written', False)
            continue
        passed &= report(f'{name} {page} SHA-256 equals expected/page.sha256 ({expected[page][:12]})', digest(p) == expected[page])
        els = page_text.elements(p.read_text(encoding='utf-8'))
        want = [(r['element'], r['text']) for r in read_tsv(folder / elements)]
        passed &= report(f'{name} {len(els)} element texts of {page} equal {elements}', els == want)
        bad = record_check.check(folder / record, out / 'derive' / 'facts.tsv', els, drawn)
        for b in bad[:10]:
            print('  ' + b)
        passed &= report(f'{name} {record}: every number bound to facts.tsv, every element as recorded ({len(read_tsv(folder / record))} rows)', not bad)
    # 3. the picture (optional)
    if render:
        probe = subprocess.run([sys.executable, '-I', '-B', '-c', RENDERER], capture_output=True, text=True, encoding='utf-8')
        print(f"INFO | renderer: {probe.stdout.strip() or 'not found: ' + probe.stderr.strip()[-200:]}")
        ok = run([folder / 'build' / 'build.py', '--out', out / 'render'], ROOT)
        passed &= report(f'{name} build.py rendered', ok)
        for page, picture, record, elements in pages:
            new = out / 'render' / picture
            if not (ok and new.is_file()):
                passed &= report(f'{name} {picture} rendered', False)
                continue
            same_bytes = new.read_bytes() == (folder / picture).read_bytes()
            try:
                from PIL import Image, ImageChops
            except ImportError:
                print(f'  {name} {picture}: byte-identical {same_bytes}; Pillow not found, pixels not compared')
                continue
            a, b = Image.open(new).convert('RGB'), Image.open(folder / picture).convert('RGB')
            passed &= report(f'{name} {picture} rendered at the posted size {b.size[0]} x {b.size[1]}', a.size == b.size)
            if a.size == b.size:
                diff = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v else 0)
                n = diff.histogram()[255]
                print(f'INFO | {name} {picture}: byte-identical {same_bytes}; pixels that differ {n} of {a.size[0] * a.size[1]}'
                      f" ({'pixel-identical' if n == 0 else 'not pixel-identical: see REPRODUCE.md, level 4'})")
    return passed


def self_test(name, out):
    """Add one dollar to the first counted grant in a copy of data/committed/; the figure must then fail."""
    folder = ROOT / FIGURES[name][0]
    gid = read_tsv(folder / 'rows.tsv')[0]['grant_id']
    data = out / 'data-copy'
    shutil.copytree(ROOT / 'data' / 'committed', data)
    path = data / 'grants_committed.tsv'
    lines = path.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    i_id, i_usd = head.index('grant_id'), head.index('amount_usd')
    for k, line in enumerate(lines[1:], 1):
        cells = line.split('\t')
        if len(cells) > i_usd and cells[i_id] == gid:
            cells[i_usd] = str(int(cells[i_usd]) + 1)
            lines[k] = '\t'.join(cells)
            print(f'self-test: grant {gid} amount_usd raised by one dollar in {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}')
            break
    path.write_text('\n'.join(lines), encoding='utf-8')
    return rebuild(name, out / 'rebuild', data=data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', choices=(*FIGURES, 'all'), required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--render', action='store_true')
    mode.add_argument('--self-test', action='store_true')
    mode.add_argument('--verify-files', action='store_true')
    args = parser.parse_args()
    os.chdir(ROOT)
    names = list(FIGURES) if args.figure == 'all' else [args.figure]
    passed = True
    try:
        if args.verify_files:
            for name in names:
                passed &= verify_folder(name)
        else:
            Path('out').mkdir(exist_ok=True)
            out = Path(mkdtemp(prefix='posted-', dir='out')).resolve()
            print(f'Output: {out.relative_to(ROOT)}')
            for name in names:
                print(f'Figure: {name}')
                if args.self_test:
                    passed &= self_test(name, out / name)
                else:
                    passed &= rebuild(name, out / name, render=args.render)
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        print(f'FAIL | {exc}')
        passed = False
    print('REPRODUCED' if passed else 'NOT REPRODUCED')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
