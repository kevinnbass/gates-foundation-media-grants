"""GR2, media grants filed under Global Policy and Advocacy: every number of the figure counted from data/committed/ by script.

Rules (the figure's): the grants to news outlets and journalism organisations (exact listed grantee name with one of those two classes in
data/committed/grantee_classification.tsv; the third class, other media producers, is counted for the note only). A grant's division is
the column division of data/committed/grants_committed.tsv as the list prints it; a grant filed under several divisions (separated by
'|') is divided equally among them. Sums are exact fractions, printed rounded to the nearest dollar (half to even). The baseline
divides every grant of the whole list the same way (grants with no division count in the whole list's total only).
Writes, into the folder given (default: this folder): facts.tsv (key, value, how) and rows.tsv (the grants of the two classes).
Run from anywhere: python3 -I -B derive.py [--out <folder>] [--data <a copy of data/committed>]"""
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'common'))
import committed_media as C  # noqa: E402

GRANTS = 'data/committed/grants_committed.tsv joined to data/committed/grantee_classification.tsv on grantee'
GPA = 'Global Policy and Advocacy'
TWO = ('News outlet', 'Journalism organisation')


def divisions(value):
    return [d for d in dict.fromkeys(x.strip() for x in value.split('|')) if d]


def split(rows):
    """dollars by division (exact), and by (division, organisation)"""
    div, org = defaultdict(Fraction), defaultdict(Fraction)
    for r in rows:
        ds = divisions(r['division'])
        for d in ds:
            part = Fraction(int(r['amount_usd']), len(ds))
            div[d] += part
            org[(d, r.get('organisation_on_figure', ''))] += part
    return div, org


def pct4(a, b):
    return f'{float(Fraction(a) / Fraction(b)) * 100:.4f}'


def main(out, data=C.DATA):
    whole = C.all_grants(data)
    media = C.media_grants(data)
    two = [r for r in media if r['category'] in TWO]
    F = C.Facts()
    wdiv, _ = split(whole)
    wtot = sum(int(g['amount_usd']) for g in whole)
    F.add('list.total_usd', wtot, 'data/committed/grants_committed.tsv: sum of amount_usd of every grant on the list')
    F.add('list.gpa_usd', round(wdiv[GPA]), f'data/committed/grants_committed.tsv: amount_usd divided equally among the divisions of each grant, summed for {GPA}')
    F.add('list.gpa_share', pct4(wdiv[GPA], wtot), 'list.gpa_usd / list.total_usd, percent (exact fractions)')
    F.add('two.grants', len(two), f'{GRANTS}: count of rows whose class is news outlet or journalism organisation')
    F.add('two.organisations', len({r['organisation_on_figure'] for r in two}), f'{GRANTS}: distinct display_name of those rows')
    F.add('two.total_usd', sum(r['amount_usd'] for r in two), f'{GRANTS}: sum of amount_usd of those rows')
    div, org = split(two)
    ranked = sorted(div.items(), key=lambda t: -t[1])
    for i, (d, v) in enumerate(ranked):
        F.add(f'division.{i}.name', d, f'division ranked {i + 1} by dollars of the two classes')
        F.add(f'division.{i}.usd', round(v), f'{GRANTS}: amount_usd of the two classes divided equally among each grant\'s divisions, summed for {d}')
    F.add('gpa.share', pct4(div[GPA], sum(div.values())), f'{GPA} / all dollars of the two classes, percent (exact fractions)')
    for c, tag in (('News outlet', 'n'), ('Journalism organisation', 'j'), ('Other media producer', 'o')):
        rows = [r for r in media if r['category'] == c]
        cdiv, corg = split(rows)
        ctot = sum(r['amount_usd'] for r in rows)
        F.add(f'{tag}.total_usd', ctot, f'{GRANTS}: sum of amount_usd where class = {c}')
        F.add(f'{tag}.gpa_usd', round(cdiv[GPA]), f'as division sums, class = {c}, division {GPA}')
        F.add(f'{tag}.gpa_share', pct4(cdiv[GPA], ctot), f'{tag}.gpa_usd / {tag}.total_usd, percent (exact fractions)')
        if c == 'Other media producer':
            continue
        orgs = sorted(((o, v) for (d, o), v in corg.items() if d == GPA and v), key=lambda t: (-t[1], t[0]))
        F.add(f'{tag}.gpa_organisations', len(orgs), f'count of organisations of class {c} with dollars filed under {GPA}')
        big = [(o, v) for o, v in orgs if v >= 1000000]
        for i, (o, v) in enumerate(big):
            F.add(f'{tag}.{i}.name', o, f'{c} ranked {i + 1} by dollars filed under {GPA} (display_name)')
            F.add(f'{tag}.{i}.usd', round(v), f'as {tag}.gpa_usd, where display_name = {o}')
        rest = orgs[len(big):]
        F.add(f'{tag}.more.organisations', len(rest), f'organisations of class {c} under $1,000,000 filed under {GPA}')
        F.add(f'{tag}.more.usd', round(sum(v for o, v in rest)), 'their dollars together')
    three = sum(r['amount_usd'] for r in media)
    _, all_org = split(media)
    three_gpa = sum(v for (d, o), v in all_org.items() if d == GPA)
    F.add('three.total_usd', three, f'{GRANTS}: sum of amount_usd of the three media classes')
    F.add('three.gpa_usd', round(three_gpa), f'as division sums, all three classes, division {GPA}')
    F.add('three.gpa_share', pct4(three_gpa, three), 'three.gpa_usd / three.total_usd, percent (exact fractions)')
    F.add('list.updated', C.update_line(data), 'data/committed/SOURCE.tsv column updated_line')
    out.mkdir(parents=True, exist_ok=True)
    F.write(out / 'facts.tsv')
    C.write_rows(out / 'rows.tsv', sorted(two, key=lambda r: (r['date_committed'], r['grant_id'])))
    print(f'derive GR2: {len(F.rows)} facts, {len(two)} grant rows written in {out}')


if __name__ == '__main__':
    arg = lambda k, d: Path(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(arg('--out', HERE), arg('--data', C.DATA))
