#!/usr/bin/env python3
"""Recounts every number and name of the two pictures from the repository's table of the foundation's list
(data/committed/grants_committed.tsv, read with csv quoting; SOURCE.tsv for the list's own heading) and this folder's input/ tables,
and writes:
  facts.tsv   the totals, counts and amounts the pictures' numbers are made from, with how each is counted; shares are computed from
              them and stand in record.tsv; the amounts in the notes are names' totals in rows.tsv, or facts here (the sum of the
              offices at place 3, each "largest of them")
  rows.tsv    every printed name on the list, ranked by committed total (names with equal totals by name): committed total, grants,
              years and dates; written with csv quoting (a name with a quotation mark is quoted)
  record.tsv  every text element and mark of the two pictures: id, image, kind, text as drawn, mark value, the facts it rests on
The notes under the forty rows follow one rule: up to three names printed apart, each with its own total; with more, their number
and "the largest of them" with its total; where ten or more are of the first kind (named as an office ...), their number and their
sum marked "together". No other sum of names printed apart is drawn.
Python 3.10 or newer, standard library only. Run from the repository root:
  python3 -I -B figures/gates-whole-list/derive.py --out <folder>
Removes nothing."""
import argparse, csv, sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tsv(p):
    """this folder's tables and input/: plain tab-separated text, no cell quoted"""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE, quotechar=None))


def tsv_quoted(p):
    """data/committed/: tab-separated with csv quoting (a cell with a quotation mark is quoted, its marks doubled)"""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def pct(a, b, nd=1):
    return str((Decimal(a) * 100 / Decimal(b)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def usd(n):
    return f'${int(n):,}'


def bn(n):
    return '$' + str((Decimal(int(n)) / Decimal(10**9)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)) + ' billion'


def count(root):
    rows = tsv_quoted(root / 'data' / 'committed' / 'grants_committed.tsv')
    heading = tsv_quoted(root / 'data' / 'committed' / 'SOURCE.tsv')[0]['updated_line'].strip('"')
    saved = {r['fact']: r['value'] for r in tsv(HERE / 'input' / 'source_dates.tsv')}['the_list_saved_on_utc']
    g = [{'id': r['grant_id'], 'name': r['grantee'], 'date': r['date'], 'year': r['year'], 'months': r['months'], 'usd': int(r['amount_usd'])} for r in rows]
    tot = sum(x['usd'] for x in g)
    by = defaultdict(lambda: {'usd': 0, 'n': 0, 'dates': []})
    for x in g:
        if x['name']:
            b = by[x['name']]; b['usd'] += x['usd']; b['n'] += 1; b['dates'].append(x['date'])
    ranked = sorted(by.items(), key=lambda kv: (-kv[1]['usd'], kv[0]))
    rank = {n: i + 1 for i, (n, _) in enumerate(ranked)}
    amounts = sorted(x['usd'] for x in g)
    n = len(amounts)
    med = Decimal(amounts[n // 2]) if n % 2 else Decimal(amounts[n // 2 - 1] + amounts[n // 2]) / 2
    bands = [('under $100,000', 0, 10**5), ('$100,000 to under $1 million', 10**5, 10**6), ('$1 million to under $10 million', 10**6, 10**7),
             ('$10 million to under $100 million', 10**7, 10**8), ('$100 million or more', 10**8, None)]
    B = []
    for lab, lo, hi in bands:
        s = [x for x in g if x['usd'] >= lo and (hi is None or x['usd'] < hi)]
        B.append({'band': lab, 'n': len(s), 'usd': sum(x['usd'] for x in s), 'names': len({x['name'] for x in s if x['name']})})
    big = sorted(g, key=lambda x: (-x['usd'], x['id']))[:25]
    return {'g': g, 'tot': tot, 'by': by, 'ranked': ranked, 'rank': rank, 'med': med, 'bands': B, 'big': big, 'heading': heading, 'saved': saved}


def derive(root):
    C = count(root)
    g, tot, by, ranked, rank = C['g'], C['tot'], C['by'], C['ranked'], C['rank']
    apart = tsv(HERE / 'input' / 'names_printed_apart.tsv')
    F = []  # facts: key, value, how

    def fact(k, v, how):
        F.append((k, str(v), how)); return v
    LIST = 'data/committed/grants_committed.tsv'
    names = fact('list.names', len(by), f'{LIST}: distinct non-empty grantee')
    grants = fact('list.grants', len(g), f'{LIST}: rows')
    fact('list.committed_usd', tot, f'{LIST}: sum of amount_usd')
    dates = sorted(x['date'] for x in g)
    fact('list.first_date', dates[0], f'{LIST}: smallest date'); fact('list.last_date', dates[-1], f'{LIST}: largest date')
    nn = fact('list.grants_with_no_name', sum(1 for x in g if not x['name']), f'{LIST}: rows with an empty grantee')
    u40 = fact('top40.committed_usd', sum(v['usd'] for _, v in ranked[:40]), 'rows.tsv: sum of committed_usd over places 1 to 40')
    n40 = fact('top40.grants', sum(v['n'] for _, v in ranked[:40]), 'rows.tsv: sum of grants over places 1 to 40')
    p40 = fact('top40.pct', pct(u40, tot), 'top40.committed_usd / list.committed_usd, one decimal, half up')
    bil = [v['usd'] for _, v in ranked if v['usd'] >= 10**9]
    n11 = fact('billion.names', len(bil), 'rows.tsv: names with committed_usd >= 1000000000')
    u11 = fact('billion.committed_usd', sum(bil), 'rows.tsv: their sum')
    fact('billion.pct', pct(u11, tot), 'billion.committed_usd / list.committed_usd')
    fact('places12to40.committed_usd', u40 - u11, 'top40.committed_usd - billion.committed_usd (the 11 are places 1 to 11)')
    fact('rest.committed_usd', tot - u40, 'list.committed_usd - top40.committed_usd (includes the grants with no name)')
    one = fact('names.with_one_grant', sum(1 for v in by.values() if v['n'] == 1), 'rows.tsv: grants == 1')
    tot_count = defaultdict(int)
    for v in by.values():
        tot_count[v['usd']] += 1
    fact('names.sharing_a_total', sum(1 for v in by.values() if tot_count[v['usd']] > 1), 'rows.tsv: names whose committed_usd equals that of at least one other name (their places are by name order)')
    fact('median_grant_usd', C['med'], f'{LIST}: median of amount_usd')
    mx = max(g, key=lambda x: x['usd'])
    fact('largest_grant.usd', mx['usd'], f'{LIST}: largest amount_usd ({mx["id"]})')
    R = []

    def add(i, img, kind, text, facts='', value=''):
        R.append([i, str(img), kind, text, str(value), facts])
    upd = f'"{C["heading"]}"'
    add('k1', 1, 'kicker', "The Gates Foundation's list of committed grants, 1994 to 2026 · 1 of 2", 'list.first_date; list.last_date')
    add('t1', 1, 'title', f"40 of the {names:,} names on the Gates Foundation's list of committed grants account for {p40}% of its {bn(tot)}", 'list.names; top40.pct; list.committed_usd')
    add('s1', 1, 'subtitle', f"Every grant on the foundation's own list, marked {upd}. Each bar is the total committed to one name as the list prints it, largest first; red marks the {n11} names with $1 billion or more.", 'billion.names')
    for i, txt, k in [('tile_grants_v', f'{grants:,}', 'list.grants'), ('tile_grants_l', 'grants', ''), ('tile_usd_v', usd(tot), 'list.committed_usd'), ('tile_usd_l', 'committed', ''),
                      ('tile_names_v', f'{names:,}', 'list.names'), ('tile_names_l', 'printed names', ''), ('tile_dates_v', f'{dates[0]} to {dates[-1]}', 'list.first_date; list.last_date'),
                      ('tile_dates_l', 'dates committed', ''), ('tile_upd_v', upd, 'SOURCE.tsv updated_line'), ('tile_upd_l', 'printed at the head of the list', '')]:
        add(i, 1, 'tile' if k else 'tile_label', txt, k)
    add('whole_h', 1, 'label', 'The whole list as one bar')
    add('whole_m11', 1, 'mark', '', 'billion.committed_usd', u11)
    add('whole_m40', 1, 'mark', '', 'places12to40.committed_usd', u40 - u11)
    add('whole_mrest', 1, 'mark', '', 'rest.committed_usd', tot - u40)
    add('whole_l11', 1, 'label', f'{n11} names: {usd(u11)}, {pct(u11, tot)}%', 'billion.names; billion.committed_usd; billion.pct')
    add('whole_l40', 1, 'label', f'places 12 to 40: {usd(u40 - u11)}, {pct(u40 - u11, tot)}%', 'places12to40.committed_usd')
    add('whole_lrest', 1, 'label', f'the other {names - 40:,} names, and {nn} grants with no name printed: {usd(tot - u40)}, {pct(tot - u40, tot)}%', 'list.names; list.grants_with_no_name; rest.committed_usd')
    add('whole_l40sum', 1, 'label', f'The 40 largest names: {usd(u40)} in {n40:,} grants, {p40}% of the list', 'top40.committed_usd; top40.grants; top40.pct')
    add('lg_red', 1, 'legend', '$1 billion or more')
    add('lg_gray', 1, 'legend', 'under $1 billion')
    add('lg_apart', 1, 'legend', '◆ the list prints other names apart for it (offices, schools, or names that carry part of its name, its initials or its website); none is in its total', 'input/names_printed_apart.tsv')
    for i, txt in (('h_place', 'Place'), ('h_name', 'Name as the list prints it'), ('h_bar', 'Committed, total of the name'), ('h_grants', 'Grants, years dated'), ('h_pct', 'Share'), ('h_run', 'Running share')):
        add(i, 1, 'column_head', txt)
    ap = defaultdict(list)
    for a in apart:
        ap[a['large_name_as_printed']].append(a)
    of_large = {a['other_name_as_printed']: a['large_name_as_printed'] for a in apart}
    run = 0
    for p in range(1, 41):
        name, v = ranked[p - 1]
        run += v['usd']
        lines = ap.get(name, [])
        k = f'top40.{p}'
        fact(f'{k}.committed_usd', v['usd'], f'rows.tsv place {p}')
        add(f'r{p}_place', 1, 'place', str(p), f'{k}')
        add(f'r{p}_name', 1, 'name', name + (' ◆' if lines else ''), f'{k}; input/names_printed_apart.tsv')
        add(f'r{p}_bar', 1, 'mark', '', f'{k}.committed_usd', v['usd'])
        add(f'r{p}_usd', 1, 'amount', usd(v['usd']), f'{k}.committed_usd')
        a, b = min(v['dates'])[:4], max(v['dates'])[:4]
        add(f'r{p}_grants', 1, 'grants_years', f"{v['n']:,} grant{'s' if v['n'] != 1 else ''}, {a if a == b else a + '-' + b}", f'rows.tsv place {p}: grants, first_year, last_year')
        add(f'r{p}_pct', 1, 'share', pct(v['usd'], tot, 2) + '%', f'{k}.committed_usd / list.committed_usd, two decimals')
        add(f'r{p}_run', 1, 'running_share', pct(run, tot) + '%', f'rows.tsv: sum over places 1 to {p} / list.committed_usd, one decimal')
        parts, pf = [], []
        if lines:
            # the rule: up to three names printed apart, each with its own total; with more, their number and "the largest of them"
            # with its total; where ten or more are of the first kind, their number and their sum marked "together"
            offices = [x for x in lines if x['kind'].startswith('named as an office')]
            if len(lines) <= 3:
                parts.append('Printed apart: ' + '; '.join(f"{x['other_name_as_printed']} {usd(by[x['other_name_as_printed']]['usd'])}" + (f" (place {rank[x['other_name_as_printed']]})" if rank[x['other_name_as_printed']] <= 40 else '') for x in lines) + '. None is in this total.')
                pf.append('rows.tsv: ' + '; '.join(f"place {rank[x['other_name_as_printed']]}" for x in lines))
            elif len(offices) >= 10:
                among = sorted(rank[x['other_name_as_printed']] for x in offices if rank[x['other_name_as_printed']] <= 40)
                osum = fact(f'apart.{p}.offices_together', sum(by[x['other_name_as_printed']]['usd'] for x in offices),
                            f"rows.tsv: sum of committed_usd of the {len(offices)} names printed apart for place {p} whose kind in input/names_printed_apart.tsv begins 'named as an office' (places {', '.join(str(rank[x['other_name_as_printed']]) for x in offices)}); in no name's total")
                parts.append(f"Printed apart: {len(lines)} other names, {len(offices)} of them its country and regional offices ({usd(osum)} together; {dict(enumerate(['zero', 'one', 'two', 'three', 'four', 'five']))[len(among)]} of them at places {', '.join(map(str, among[:-1]))} and {among[-1]}). None is in this total.")
                pf.append(f'apart.{p}.offices_together')
            else:
                big1 = max(lines, key=lambda x: (by[x['other_name_as_printed']]['usd'], x['other_name_as_printed']))
                lg = fact(f'apart.{p}.largest', by[big1['other_name_as_printed']]['usd'],
                          f"rows.tsv place {rank[big1['other_name_as_printed']]}: the largest committed_usd among the {len(lines)} names printed apart for place {p} in input/names_printed_apart.tsv")
                parts.append(f"Printed apart: {len(lines)} other names, the largest of them {usd(lg)}. None is in this total.")
                pf.append(f'apart.{p}.largest')
        if name in of_large:
            parts.append(f'A name of its own on the list, printed apart from {of_large[name]} (place {rank[of_large[name]]}).')
            pf.append(f'rows.tsv: place {rank[of_large[name]]}')
        if int(b) < 2024:
            parts.append(f"Its last grant on the list is dated {max(v['dates'])}.")
            pf.append(f'rows.tsv place {p}: last_date')
        if parts:
            add(f'r{p}_note', 1, 'note', ' '.join(parts), '; '.join(pf) + (f'; input/names_printed_apart.tsv (place {p})' if lines or name in of_large else ''))
    add('f1_a', 1, 'foot', 'Committed, not paid: each amount is the whole commitment, booked in the month it was committed, whatever the length of the grant. Dollars as printed, not adjusted for prices.')
    add('f1_b', 1, 'foot', "Names as the list prints them: a name's total and its place are those of that printed name; names the list prints apart are never added to it. GAVI Alliance and The GAVI Campaign are two names on the list. Places are by committed total; years are the years of the date committed.")
    add('f1_c', 1, 'foot', 'Not drawn: the division, topic and region labels the list prints with its grants, and the country it prints for the grantee, which is where the grantee is, not where the money is used.')
    src_line = f"Counted by script from the list. Source: Bill & Melinda Gates Foundation, Committed Grants, gatesfoundation.org/about/committed-grants, marked {upd}, saved {C['saved']}. Tables: github.com/kevinnbass/gates-foundation-media-grants."
    add('f1_src', 1, 'source', src_line, 'data/committed/SOURCE.tsv; input/source_dates.tsv')
    Bd = C['bands']
    add('k2', 2, 'kicker', "The Gates Foundation's list of committed grants, 1994 to 2026 · 2 of 2", 'list.first_date; list.last_date')
    add('t2', 2, 'title', f"{Bd[4]['n']} grants of $100 million or more account for {pct(Bd[4]['usd'], tot)}% of the dollars on the list. The {Bd[0]['n']:,} grants under $100,000 account for {pct(Bd[0]['usd'], tot)}%.", 'band.4; band.0')
    add('s2', 2, 'subtitle', f"All {grants:,} grants on the foundation's own list ({usd(tot)} committed, marked {upd}), grouped by the size of the single grant; then the 25 largest single grants.", 'list.grants; list.committed_usd')
    add('tile2_med_v', 2, 'tile', usd(C['med']), 'median_grant_usd')
    add('tile2_med_l', 2, 'tile_label', 'the median grant: half are at or under it')
    add('tile2_one_v', 2, 'tile', f'{one:,} of {names:,}', 'names.with_one_grant; list.names')
    add('tile2_one_l', 2, 'tile_label', f'names with one grant ({pct(one, names)}%)', 'names.with_one_grant / list.names')
    add('tile2_big_v', 2, 'tile', usd(mx['usd']), 'largest_grant.usd')
    add('tile2_big_l', 2, 'tile_label', f"the largest grant: {mx['name']}, {mx['date']}", 'largest_grant.usd')
    add('a_head', 2, 'panel_head', 'Every grant on the list, by its size')
    add('lg2_g', 2, 'legend', 'share of the grants')
    add('lg2_d', 2, 'legend', 'share of the dollars committed')
    for j, x in enumerate(Bd):
        fact(f'band.{j}.grants', x['n'], f"{LIST}: rows with amount_usd in {x['band']}"); fact(f'band.{j}.committed_usd', x['usd'], 'their sum'); fact(f'band.{j}.names', x['names'], 'distinct non-empty grantee among them')
        add(f'z{j}_band', 2, 'band', x['band'], f'band.{j}')
        add(f'z{j}_gbar', 2, 'mark', '', f'band.{j}.grants / list.grants', pct(x['n'], grants))
        add(f'z{j}_dbar', 2, 'mark', '', f'band.{j}.committed_usd / list.committed_usd', pct(x['usd'], tot))
        add(f'z{j}_gl', 2, 'band_grants', f"{x['n']:,} grants, {pct(x['n'], grants)}%", f'band.{j}.grants')
        add(f'z{j}_dl', 2, 'band_usd', f"{usd(x['usd'])}, {pct(x['usd'], tot)}%", f'band.{j}.committed_usd')
        add(f'z{j}_nl', 2, 'band_names', f"{x['names']:,} names", f'band.{j}.names')
    add('b_head', 2, 'panel_head', 'The 25 largest single grants, under the names the list prints')
    for i, txt in (('bh_place', 'Place'), ('bh_name', 'Name as the list prints it'), ('bh_date', 'Date committed'), ('bh_usd', 'Committed'), ('bh_pct', 'Share of the dollars')):
        add(i, 2, 'column_head', txt)
    for p, x in enumerate(C['big'], 1):
        k = f'largest.{p}'
        fact(f'{k}.committed_usd', x['usd'], f"{LIST}: grant {x['id']}, place {p} by amount_usd (ties by grant_id)")
        add(f'g{p}_place', 2, 'place', str(p), k)
        add(f'g{p}_name', 2, 'name', x['name'], f"{k} ({x['id']})")
        add(f'g{p}_date', 2, 'date', x['date'], f"{k} ({x['id']})")
        add(f'g{p}_bar', 2, 'mark', '', f'{k}.committed_usd', x['usd'])
        add(f'g{p}_usd', 2, 'amount', usd(x['usd']), f'{k}.committed_usd')
        add(f'g{p}_pct', 2, 'share', pct(x['usd'], tot, 2) + '%', f'{k}.committed_usd / list.committed_usd')
    s25 = fact('largest25.committed_usd', sum(x['usd'] for x in C['big']), 'sum over largest.1 to largest.25')
    add('b_sum', 2, 'label', f'The 25 together: {usd(s25)}, {pct(s25, tot)}% of the list.', 'largest25.committed_usd')
    add('f2_a', 2, 'foot', 'Committed, not paid: each amount is the whole commitment, booked in the month it was committed, whatever the length of the grant. Dollars as printed, not adjusted for prices; a 1999 grant and a 2026 grant are set side by side in the dollars of each year.')
    add('f2_b', 2, 'foot', "Names as the list prints them; GAVI Alliance and The GAVI Campaign are two names on the list. Bands are of the single grant's committed amount. Grants dated 2026 on the list run to 2026-12; the list is marked updated on 1 December.")
    add('f2_c', 2, 'foot', 'Not drawn: the division, topic and region labels the list prints with its grants, and the country it prints for the grantee, which is where the grantee is, not where the money is used.')
    add('f2_src', 2, 'source', src_line, 'data/committed/SOURCE.tsv; input/source_dates.tsv')
    rows = [(i + 1, n, v['usd'], v['n'], min(v['dates'])[:4], max(v['dates'])[:4], min(v['dates']), max(v['dates'])) for i, (n, v) in enumerate(ranked)]
    return F, R, rows


def write(out, F, R, rows):
    if out.exists() and any(out.iterdir()):
        sys.exit(f'derive.py: {out} exists and is not empty; give a new folder (nothing is overwritten)')
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'facts.tsv', 'w', encoding='utf-8', newline='') as fh:
        fh.write('key\tvalue\thow\n'); fh.writelines('\t'.join(x) + '\n' for x in F)
    with open(out / 'record.tsv', 'w', encoding='utf-8', newline='') as fh:
        fh.write('id\timage\tkind\ttext\tvalue\tfacts\n'); fh.writelines('\t'.join(x) + '\n' for x in R)
    with open(out / 'rows.tsv', 'w', encoding='utf-8', newline='') as fh:   # csv quoting, as data/committed/: a name may carry a quotation mark
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['place', 'name_as_the_list_prints_it', 'committed_usd', 'grants', 'first_year', 'last_year', 'first_date', 'last_date'])
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--root', default='.', help='the repository root (default: the current folder)')
    a = ap.parse_args()
    F, R, rows = derive(Path(a.root))
    write(Path(a.out), F, R, rows)
    print(f'derived: {len(F)} facts, {len(R)} record rows, {len(rows)} printed names ranked in rows.tsv')
    return 0


if __name__ == '__main__':
    sys.exit(main())
