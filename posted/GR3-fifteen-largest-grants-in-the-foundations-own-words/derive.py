"""GR3, the fifteen largest grants to media organisations in the foundation's own words: every number counted from data/committed/.

Rule: the media grants (exact listed grantee name classed as a news outlet, a journalism organisation or another media producer in
data/committed/grantee_classification.tsv), ranked by amount committed, largest first, ties by grant id; the first fifteen. The quoted
purposes are not counted here: this repository does not publish the list's purpose column; the fifteen purposes stand in record.tsv and
quotes.tsv exactly as the figure prints them, and posted/common/check_quotes.py compares them with the foundation's download.
Writes, into the folder given (default: this folder): facts.tsv (key, value, how) and rows.tsv (the fifteen grant rows).
Run from anywhere: python3 -I -B derive.py [--out <folder>] [--data <a copy of data/committed>]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import committed_media as C  # noqa: E402

GRANTS = 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee'


def main(out, data=C.DATA):
    media = C.media_grants(data)
    F = C.Facts()
    F.add('media.grants', len(media), f'{GRANTS}: count of the media grants')
    F.add('media.organisations', len({r['organisation_on_figure'] for r in media}), f'{GRANTS}: count of distinct display_name')
    F.add('media.total_usd', sum(r['amount_usd'] for r in media), f'{GRANTS}: sum of amount_usd')
    F.add('media.first_year', min(r['year'] for r in media), f'{GRANTS}: smallest year')
    ranked = sorted(media, key=lambda r: (-r['amount_usd'], r['grant_id']))
    top = ranked[:15]
    for i, r in enumerate(top, 1):
        k = f'rank.{i}'
        F.add(k + '.place', i, 'place by amount_usd, largest first, ties by grant_id')
        F.add(k + '.grant_id', r['grant_id'], f'{GRANTS}: column grant_id')
        F.add(k + '.grantee', r['grantee_as_listed'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column grantee')
        F.add(k + '.organisation', r['organisation_on_figure'], f'data/committed/grantee_classification.tsv grantee={r["grantee_as_listed"]}, column display_name')
        F.add(k + '.class', r['category'], f'data/committed/grantee_classification.tsv grantee={r["grantee_as_listed"]}, column class')
        F.add(k + '.date', r['date_committed'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column date')
        F.add(k + '.usd', r['amount_usd'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column amount_usd')
    F.add('rank.16.usd', ranked[15]['amount_usd'], f'the sixteenth: grant_id {ranked[15]["grant_id"]} (shows the fifteenth is not tied)')
    t = F.add('fifteen.total_usd', sum(r['amount_usd'] for r in top), 'sum of the fifteen amounts')
    F.add('fifteen.share', f"{100 * t / F.values['media.total_usd']:.4f}", 'fifteen.total_usd / media.total_usd, percent')
    for c in C.CLASSES:
        F.add(f'fifteen.class.{c}', sum(1 for r in top if r['category'] == c), f'of the fifteen, class {c}')
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', top)
    print(f'derive GR3: {len(F.rows)} facts, {len(top)} grant rows written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
