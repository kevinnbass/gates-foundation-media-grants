"""GO3, media grants by the year of the grant: every number of the figure counted from data/committed/ by script.

Rule: the media grants are the grants on the foundation's list whose exact listed grantee name is classed as a news outlet, a
journalism organisation or another media producer (data/committed/grantee_classification.tsv). Each grant counts whole in the year
of its date (column year of data/committed/grants_committed.tsv), split by class; 2026 runs to the list's update date. Writes, into
the folder given (default: this folder):
  facts.tsv          key, value, how it is counted
  rows.tsv           the 524 grant rows
  input/values.json  the values the builder reads (the keys of the figure's original recount)
Run from anywhere: python3 -I -B derive.py [--out <folder>] [--data <a copy of data/committed>]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import committed_media as C  # noqa: E402

GRANTS = 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee'


def main(out, data=C.DATA):
    media = C.media_grants(data)
    F = C.Facts()
    years = [str(y) for y in range(int(min(r['year'] for r in media)), int(max(r['year'] for r in media)) + 1)]
    F.add('media.first_year', years[0], f'{GRANTS}: smallest year of the media grants')
    F.add('media.last_year', years[-1], f'{GRANTS}: largest year of the media grants')
    F.add('media.total_usd', sum(r['amount_usd'] for r in media), f'{GRANTS}: sum of amount_usd of the media grants')
    F.add('media.grants', len(media), f'{GRANTS}: count of the media grants')
    by = {}
    for y in years:
        rows = [r for r in media if r['year'] == y]
        by[y] = {'total': F.add(f'year.{y}.total_usd', sum(r['amount_usd'] for r in rows), f'{GRANTS}: sum of amount_usd where year = {y}')}
        F.add(f'year.{y}.grants', len(rows), f'{GRANTS}: count of rows where year = {y}')
        for c in C.CLASSES:
            by[y][c] = F.add(f'year.{y}.{c}', sum(r['amount_usd'] for r in rows if r['category'] == c), f'{GRANTS}: sum of amount_usd where year = {y} and class = {c}')
    big = max(years, key=lambda y: by[y]['total'])
    F.add('largest.year', big, 'the year with the largest sum')
    F.add('largest.total_usd', by[big]['total'], f'year.{big}.total_usd')
    F.add('since2016.total_usd', sum(by[y]['total'] for y in years if y >= '2016'), f'{GRANTS}: sum of amount_usd where year >= 2016')
    g = {r['grant_id']: r for r in media}['OPP1017359']
    F.add('grant.OPP1017359.organisation', g['organisation_on_figure'], 'data/committed/grantee_classification.tsv grantee=' + g['grantee_as_listed'] + ', column display_name')
    F.add('grant.OPP1017359.amount_usd', g['amount_usd'], 'data/committed/grants_committed.tsv grant_id=OPP1017359, column amount_usd')
    F.add('grant.OPP1017359.year', g['year'], 'data/committed/grants_committed.tsv grant_id=OPP1017359, column year')
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', sorted(media, key=lambda r: (r['date_committed'], r['grant_id'])))
    values = {'O3 by year': by, 'O3 largest year': [big, by[big]['total']], 'O3 dated 2016 or later': F.values['since2016.total_usd'],
              'O2 total usd': F.values['media.total_usd'], 'O3 2010 BBC Media Action grant': g['amount_usd']}
    (out / 'input').mkdir(exist_ok=True)
    (out / 'input' / 'values.json').write_text(json.dumps({'values': values}, indent=1, ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
    print(f'derive GO3: {len(F.rows)} facts, {len(media)} grant rows; values.json written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
