"""Rebuild and compare the 2017 to 2024 paid grant figure."""

import argparse
import csv
from decimal import DecimalException
from hashlib import sha256
from os.path import relpath
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

import classification
import compare_outputs
from tables import (
    MEDIA, MEDIA_FIELDS, ORG_FIELDS, facts, join, keyed, left_out, organisations,
    payee_totals, read_tsv, return_totals, summary, write_tsv,
)

DATA = Path('data')
EXPECTED = Path('expected')
MASTER_NAME = 'grants_paid_2017_2024.tsv'
PAYEE_NAME = 'payee_classification.tsv'
ORIGINAL_PNG = Path('figure/gates-media-2017-2024-paid.png')
FIGURE_FILE = 'gates-media-flow.html'


def output_dir():
    parent = Path('out')
    parent.mkdir(exist_ok=True)
    return parent / Path(mkdtemp(prefix='run-', dir=parent)).name


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def report(label, passed):
    print(f"{'PASS' if passed else 'FAIL'} | {label}")
    return passed


def verify_files():
    valid = True
    count = 0
    seen = set()
    for line in Path('SHA256SUMS').read_text(encoding='utf-8').splitlines():
        expected, filename = line.split('  ', 1)
        path = Path(filename)
        if path.is_absolute() or '..' in path.parts or path in seen:
            raise ValueError('invalid or repeated manifest entry')
        seen.add(path)
        passed = path.is_file() and file_digest(path) == expected
        valid &= report(filename, passed)
        count += 1
    return report(f'{count} files in SHA256SUMS', bool(count and valid))


def run_tool(out, name, *args):
    script = relpath(Path('src') / f'{name}.py', out)
    result = subprocess.run([sys.executable, '-I', '-B', script, *args], cwd=out,
                            capture_output=True, text=True, encoding='utf-8')
    if result.stdout:
        print(result.stdout, end='')
    if result.stderr:
        print(result.stderr, end='', file=sys.stderr)
    return result.returncode == 0


def changed_master(master, classifications, out):
    rows = [dict(row) for row in master]
    row = next(row for row in rows if classifications[row['recipient_name']]['class'] in MEDIA)
    row['grant_amount'] = str(int(row['grant_amount']) + 1)
    target = out / MASTER_NAME
    write_tsv(target, tuple(rows[0]), rows)
    print(f'Self test: added one dollar to one counted grant in {target}')
    return read_tsv(target)


def rebuild(out, self_test, render):
    master = read_tsv(DATA / MASTER_NAME)
    roster = keyed(read_tsv(DATA / PAYEE_NAME), 'recipient_as_filed')
    if self_test:
        master = changed_master(master, roster, out)
    media = join(master, roster)
    orgs = organisations(media)
    excluded = left_out(roster.values())
    lookup = keyed(read_tsv(DATA / 'lookup_payees.tsv'), 'recipient_as_filed')
    computed_facts = facts(master, media, orgs, roster, lookup,
                           read_tsv(DATA / 'committed_list_media_grants_2017_2024.tsv'))
    write_tsv(out / 'media_grants.tsv', MEDIA_FIELDS, media)
    write_tsv(out / 'organisations.tsv', ORG_FIELDS, orgs)
    write_tsv(out / 'left_out_by_rule.tsv',
              ('name_as_listed', 'grants', 'total_usd', 'reader_1', 'reader_2', 'reason_left_out'), excluded)
    write_tsv(out / 'facts.tsv', ('id', 'value', 'source'), computed_facts)

    declared_payees = {name: (int(row['n_grants']), int(row['total_usd'])) for name, row in roster.items()}
    declared_returns = {(row['tax_year'], row['object_id']): (int(row['grants']), int(row['total_usd']))
                        for row in read_tsv(DATA / 'returns.tsv')}
    passed = report('grant counts and dollars by exact filed payee', payee_totals(master) == declared_payees)
    passed &= report('grant counts and dollars by return', return_totals(master) == declared_returns)
    for name in ('media_grants.tsv', 'facts.tsv', 'organisations.tsv', 'left_out_by_rule.tsv'):
        passed &= report(name, (out / name).read_bytes() == (EXPECTED / name).read_bytes())
    content = summary(media, orgs, computed_facts)
    (out / 'summary.md').write_text(content + '\n', encoding='utf-8')
    readme = Path('README.md').read_text(encoding='utf-8')
    readme_summary = readme.partition('<!-- figure summary -->\n')[2].partition('\n<!-- end figure summary -->')[0]
    passed &= report('README figures', content == readme_summary)

    figure = out / 'figure'
    args = ('--table', 'media_grants.tsv', '--copy', relpath(DATA / 'copy.json', out),
            '--facts', 'facts.tsv', '--label-min', '1000000', '--max-labelled', '80', '--out', 'figure')
    if not report('figure builder', run_tool(out, 'build', *args)):
        return False
    passed &= report(FIGURE_FILE, compare_outputs.html(figure / FIGURE_FILE, EXPECTED / FIGURE_FILE))
    for name in ('text.tsv', 'numbers.tsv'):
        passed &= report(name, (figure / name).read_bytes() == (EXPECTED / name).read_bytes())
    passed &= report('geometry.tsv within 0.01 px',
                     compare_outputs.geometry(figure / 'geometry.tsv', EXPECTED / 'geometry.tsv'))
    checked = run_tool(out, 'check', *args)
    passed &= report('figure checker', checked)
    passed &= report('check.txt', (figure / 'check.txt').read_bytes() == (EXPECTED / 'check.txt').read_bytes())
    if render:
        if run_tool(out, 'render', 'figure/jobs.json'):
            screenshot = figure / 'gates-media-flow.png'
            print('PNG pixels: ' + ('PNG bytes match' if file_digest(screenshot) == file_digest(ORIGINAL_PNG)
                                   else 'PNG bytes differ from the supplied image'))
        else:
            print('PNG rendering did not complete')
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify-files', action='store_true')
    mode.add_argument('--self-test', action='store_true')
    mode.add_argument('--render', action='store_true')
    mode.add_argument('--prepare-classification', action='store_true')
    mode.add_argument('--compare-classification', type=Path, metavar='TSV')
    args = parser.parse_args()
    try:
        if args.verify_files:
            return 0 if verify_files() else 1
        out = output_dir()
        print(f'Output: {out}')
        if args.prepare_classification:
            classification.prepare(read_tsv(DATA / MASTER_NAME), out)
            return 0
        if args.compare_classification is not None:
            roster = keyed(read_tsv(DATA / PAYEE_NAME), 'recipient_as_filed')
            classification.compare(roster, args.compare_classification, out)
            return 0
        passed = rebuild(out, args.self_test, args.render)
    except (OSError, ValueError, KeyError, TypeError, DecimalException, csv.Error) as exc:
        print(f'FAIL | {exc}')
        passed = False
    print('REPRODUCED' if passed else 'NOT REPRODUCED')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
