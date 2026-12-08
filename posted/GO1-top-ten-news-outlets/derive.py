"""GO1, the ten news outlets with the most committed: every number of the figure counted from data/committed/ by script.

Rule: the media grants are the grants on the foundation's list whose exact listed grantee name is classed as a news outlet, a
journalism organisation or another media producer (data/committed/grantee_classification.tsv). Grants are summed by the
organisation they are grouped under (display_name); the ten news outlets with the largest total committed are ranked by that
total (the tenth and eleventh are not tied). Writes, into the folder given (default: this folder):
  facts.tsv          key, value, how it is counted
  rows.tsv           the grant rows of the ten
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
    orgs = C.organisations(media)
    news = sorted((o for o in orgs.values() if o['category'] == 'News outlet'), key=lambda o: -o['total_usd'])
    if news[9]['total_usd'] == news[10]['total_usd']:
        raise SystemExit('tenth and eleventh tied')
    top = news[:10]
    F = C.Facts()
    F.add('media.first_year', min(r['year'] for r in media), f'{GRANTS}: smallest year of the media grants')
    F.add('media.last_year', max(r['year'] for r in media), f'{GRANTS}: largest year of the media grants')
    F.add('news.organisations', len(news), f'{GRANTS}: count of organisations (display_name) whose class is news_outlet')
    for i, o in enumerate(top, 1):
        k = f'rank.{i}'
        F.add(k + '.organisation', o['organisation'], f'news outlet ranked {i} by total amount_usd committed (display_name)')
        F.add(k + '.total_usd', o['total_usd'], f'{GRANTS}: sum of amount_usd where display_name = {o["organisation"]}')
        F.add(k + '.grants', o['grants'], f'{GRANTS}: count of rows where display_name = {o["organisation"]}')
        F.add(k + '.first_year', o['first_year'], f'{GRANTS}: smallest year where display_name = {o["organisation"]}')
        F.add(k + '.last_year', o['last_year'], f'{GRANTS}: largest year where display_name = {o["organisation"]}')
    F.add('rank.11.organisation', news[10]['organisation'], 'news outlet ranked 11 (shows the tenth is not tied)')
    F.add('rank.11.total_usd', news[10]['total_usd'], f'{GRANTS}: sum of amount_usd where display_name = {news[10]["organisation"]}')
    F.add('ten.first_year', min(o['first_year'] for o in top), 'smallest first_year of the ten')
    F.add('ten.last_year', max(o['last_year'] for o in top), 'largest last_year of the ten')
    F.add('ten.total_usd', sum(o['total_usd'] for o in top), 'sum of the ten totals')
    F.add('ten.grants', sum(o['grants'] for o in top), 'sum of the ten grant counts')
    g = {r['grant_id']: r for r in media}['OPP439']
    F.add('grant.OPP439.grantee', g['grantee_as_listed'], 'data/committed/grants_committed.tsv grant_id=OPP439, column grantee')
    F.add('grant.OPP439.organisation', g['organisation_on_figure'], 'data/committed/grantee_classification.tsv grantee=' + g['grantee_as_listed'] + ', column display_name')
    F.add('grant.OPP439.amount_usd', g['amount_usd'], 'data/committed/grants_committed.tsv grant_id=OPP439, column amount_usd')
    F.add('grant.OPP439.date', g['date_committed'], 'data/committed/grants_committed.tsv grant_id=OPP439, column date')
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    ids = {i for o in top for i in o['grant_ids']}
    C.write_rows(out / 'rows.tsv', sorted((r for r in media if r['grant_id'] in ids),
                                          key=lambda r: ([o['organisation'] for o in top].index(r['organisation_on_figure']), r['date_committed'], r['grant_id'])))
    values = {'S1 top ten': [[i, o['organisation'], o['total_usd'], o['grants'], o['first_year'], o['last_year'], o['names_as_filed']] for i, o in enumerate(top, 1)],
              'S1 first year': F.values['ten.first_year'], 'S1 last year': F.values['ten.last_year']}
    (out / 'input').mkdir(exist_ok=True)
    (out / 'input' / 'values.json').write_text(json.dumps({'values': values}, indent=1, ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
    print(f'derive GO1: {len(F.rows)} facts, {len(ids)} grant rows; values.json written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
