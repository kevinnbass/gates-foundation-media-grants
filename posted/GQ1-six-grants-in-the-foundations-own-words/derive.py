"""GQ1, six of the foundation's media grants in its own words: every number of the figure counted from data/committed/ by script.

The six grants were chosen by the figure's author for the plainness of their words: a selection, not a sample (their ids and the words
underlined are in input/six.json). For each, the amount, date, grantee and organisation are read from the repository's tables; the
count of all media grants is the count of grants whose exact listed grantee name is classed as a news outlet, a journalism
organisation or another media producer in data/committed/grantee_classification.tsv. The pictures of the foundation's pages are not
recounted here: input/pages.tsv gives each page's address, the time it was fetched and the SHA-256 of the capture each crop was cut
from. Writes, into the folder given (default: this folder): facts.tsv (key, value, how) and rows.tsv (the six grant rows).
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
    by_id = {r['grant_id']: r for r in media}
    six = json.loads((HERE / 'input' / 'six.json').read_text(encoding='utf-8'))['six']
    F = C.Facts()
    F.add('media.grants', len(media), f'{GRANTS}: count of the media grants')
    rows = []
    for s in six:
        r = by_id[s['grant_id']]
        rows.append(r)
        k = f"S{s['n']}"
        F.add(k + '.grant_id', r['grant_id'], 'input/six.json')
        F.add(k + '.grantee', r['grantee_as_listed'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column grantee')
        F.add(k + '.organisation', r['organisation_on_figure'], f'data/committed/grantee_classification.tsv grantee={r["grantee_as_listed"]}, column display_name')
        F.add(k + '.class', r['category'], f'data/committed/grantee_classification.tsv grantee={r["grantee_as_listed"]}, column class')
        F.add(k + '.usd', r['amount_usd'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column amount_usd')
        F.add(k + '.date', r['date_committed'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column date')
        F.add(k + '.city', r['grantee_city'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column city')
        F.add(k + '.country', r['grantee_country'], f'data/committed/grants_committed.tsv grant_id={r["grant_id"]}, column country')
    F.add('six.first_year', min(r['year'] for r in rows), 'smallest year of the six')
    F.add('six.last_year', max(r['year'] for r in rows), 'largest year of the six')
    F.add('six.total_usd', sum(r['amount_usd'] for r in rows), 'sum of the six amounts')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', rows)
    print(f'derive GQ1: {len(F.rows)} facts, {len(rows)} grant rows written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
