"""GS5, committed to media organisations since January 2025 (two panels; the list panel beside it): every number counted from
data/committed/ by script.

Rule: the media grants (exact listed grantee name classed as a news outlet, a journalism organisation or another media producer in
data/committed/grantee_classification.tsv) whose date is in 2025 or 2026 (grants dated January 2025 or later; the list runs to its
update date). The list panel has one line per organisation and year: the sum committed in that year's grants, largest first, ties by
name; an organisation with grants in both years is on both. Writes, into the folder given (default: this folder):
  facts.tsv          key, value, how it is counted
  rows.tsv           the grant rows dated 2025 or 2026
  input/values.json  the values the builder reads (the keys of the figure's original recount)
Run from anywhere: python3 -I -B derive.py [--out <folder>] [--data <a copy of data/committed>]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import committed_media as C  # noqa: E402

GRANTS = 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
YEARS = ('2025', '2026')


def main(out, data=C.DATA):
    media = C.media_grants(data)
    late = [r for r in media if r['year'] in YEARS]
    F = C.Facts()
    F.add('first_year', YEARS[0], 'the first year counted: grants dated January of this year or later')
    F.add('last_year', YEARS[-1], 'the last year counted (the list runs to its update date)')
    F.add('since2025.total_usd', sum(r['amount_usd'] for r in late), f'{GRANTS}: sum of amount_usd where year is 2025 or 2026')
    F.add('since2025.grants', len(late), f'{GRANTS}: count of rows where year is 2025 or 2026')
    orgs = C.organisations(late)
    F.add('since2025.organisations', len(orgs), f'{GRANTS}: count of distinct display_name where year is 2025 or 2026')
    F.add('since2025.dated_2026', sum(1 for r in late if r['year'] == '2026'), f'{GRANTS}: count of rows where year is 2026')
    latest = max(r['date_committed'] for r in late)
    F.add('since2025.latest_month', latest, f'{GRANTS}: the latest date (YYYY-MM) of the media grants')
    for c in C.CLASSES:
        F.add(f'since2025.organisations.{c}', sum(1 for o in orgs.values() if o['category'] == c), f'of the organisations dated 2025 or 2026, class {c}')
    p1 = {}
    for y in YEARS:
        rows = [r for r in late if r['year'] == y]
        agg = C.organisations(rows)
        lines = [[o['organisation'], o['total_usd'], o['grants'], o['category']] for o in sorted(agg.values(), key=lambda o: (-o['total_usd'], o['organisation']))]
        p1[y] = {'total': sum(x[1] for x in lines), 'grants': len(rows), 'organisations': len(lines), 'lines': lines}
        F.add(f'year.{y}.total_usd', p1[y]['total'], f'{GRANTS}: sum of amount_usd where year = {y}')
        F.add(f'year.{y}.grants', len(rows), f'{GRANTS}: count of rows where year = {y}')
        F.add(f'year.{y}.organisations', len(lines), f'{GRANTS}: count of distinct display_name where year = {y}')
        for i, (org, usd, n, cat) in enumerate(lines, 1):
            F.add(f'year.{y}.line.{i}.organisation', org, f'line {i} of {y}, largest sum first: display_name')
            F.add(f'year.{y}.line.{i}.usd', usd, f'{GRANTS}: sum of amount_usd where year = {y} and display_name = {org}')
            F.add(f'year.{y}.line.{i}.grants', n, f'{GRANTS}: count of rows where year = {y} and display_name = {org}')
            F.add(f'year.{y}.line.{i}.class', cat, f'data/committed/grantee_classification.tsv class of {org}')
    both = sorted({x[0] for x in p1['2025']['lines']} & {x[0] for x in p1['2026']['lines']})
    F.add('both_years.organisations', len(both), 'organisations with lines in both years: ' + ', '.join(both))
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', sorted(late, key=lambda r: (r['date_committed'], r['grant_id'])))
    values = {'P1': p1, 'since 2025 total': F.values['since2025.total_usd'], 'since 2025 grants': len(late), 'since 2025 organisations': len(orgs),
              'since 2025 dated 2026': F.values['since2025.dated_2026'], 'latest month': latest,
              'latest month name': f'{MONTHS[int(latest[5:]) - 1]} {latest[:4]}', 'P1 organisations in both years': len(both)}
    for c in C.CLASSES:
        values[f'P1 organisations {c}'] = F.values[f'since2025.organisations.{c}']
    (out / 'input').mkdir(exist_ok=True)
    (out / 'input' / 'values.json').write_text(json.dumps({'values': values}, indent=1, ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
    print(f'derive GS5: {len(F.rows)} facts, {len(late)} grant rows; values.json written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
