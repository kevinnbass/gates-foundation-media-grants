#!/usr/bin/env python3
"""The polio switch of 2016: makes the tables from sources/ (copied by hand and by program from the report's pages) and tests every number of the post.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number or a table has changed
Python 3, standard library only."""
import csv, datetime, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t'))
YEARS = [(r['from_month'], r['to_month'], int(r['cases']), int(r['countries_with_cases']), r['printed_in_the_report']) for r in tsv('cases_by_year')]
BEFORE = [y for y in YEARS if y[0] < '2016-05']; AFTER = [y for y in YEARS if y[0] >= '2016-05']
LAND = {r['country']: (int(r['cases_2010_to_the_switch']), int(r['cases_from_the_switch_to_may_15_2024']), r['shot_in_routine_program_since']) for r in tsv('cases_by_country')}
DOSES = {r['what']: int(r['million_doses']) for r in tsv('doses_of_the_shot')}
GIVERS = {r['period']: (float(r['gates_foundation_million_dollars']), float(r['united_states_million_dollars'])) for r in tsv('the_two_biggest_givers')}
SWITCH = datetime.date(2016, 4, 17)      # first day of the two weeks
def tables():
    o = {'1_cases_by_year.tsv': [['year', 'before_or_after_the_switch', 'cases', 'countries_with_cases', 'printed_in_the_report']] + [[f'{a} to {b}', 'before' if a < '2016-05' else 'after', c, n, p] for a, b, c, n, p in YEARS]}
    o['2_cases_by_country.tsv'] = [['country', 'cases_2010_to_the_switch', 'cases_from_the_switch_to_may_15_2024', 'shot_in_routine_program_since']] + [[k, *v] for k, v in sorted(LAND.items(), key=lambda x: (-x[1][1], x[0]))]
    d = DOSES; h = d['confirmed as of June 2016'] / d['awarded as of February 2014, the baseline']
    gs, us = (sum(v[i] for v in GIVERS.values()) for i in (0, 1))
    o['3_other_numbers.tsv'] = [['what', 'number', 'where'],
        ['doses secured out of the doses needed, percent', f'{100 * h:.0f}', 'report, Figure 12, page 22'],
        ['cases after the switch for every case before', f'{sum(c[2] for c in AFTER) / sum(v[0] for v in LAND.values()):.1f}', 'report, Annex B, pages 49 and 50; the report says 10-fold'],
        ['cases in an average year before', f'{sum(c[2] for c in BEFORE) / len(BEFORE):.0f}', 'report, Figure 2, page 8'], ['cases in an average year after', f'{sum(c[2] for c in AFTER) / len(AFTER):.0f}', 'report, Figure 5, page 11'],
        ['Gates Foundation to the program in 2015, million dollars', f"{GIVERS['2015'][0]:.2f}", 'contributions, page 1'], ['United States to the program in 2015, million dollars', f"{GIVERS['2015'][1]:.2f}", 'contributions, page 1'],
        ['Gates Foundation 1985 to 2024, million dollars', f'{gs:.0f}', 'contributions, page 1, added up'], ['United States 1985 to 2024, million dollars', f'{us:.0f}', 'contributions, page 1, added up'],
        ['days from the WHO report (April 8) to the decision on the shots (April 12)', (datetime.date(2016, 4, 12) - datetime.date(2016, 4, 8)).days, 'A69/25; minutes of April 12, 2016'], ['days from that decision to the start of the switch (April 17)', (SWITCH - datetime.date(2016, 4, 12)).days, 'minutes of April 12, 2016; release of April 14, 2016']]
    o['4_what_the_papers_say.tsv'] = [['date', 'who_and_what', 'exact_words', 'place', 'address']] + [[r[k] for k in ('date', 'who_and_what', 'exact_words', 'place', 'address')] for r in tsv('passages')]
    return {k: '\n'.join('\t'.join(map(str, r)) for r in v) + '\n' for k, v in o.items()}
def check():
    bad = []
    def ok(what, got, want=True): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x)
    ok('years before', [y[2] for y in BEFORE], [56, 71, 58, 73, 39, 9]); ok('years after', [y[2] for y in AFTER], [13, 91, 84, 544, 1001, 758, 601, 301])
    # the same total two ways: the report's yearly table and its country table
    ok('cases after the switch: by year and by country', (sum(y[2] for y in AFTER), sum(v[1] for v in LAND.values())), (3393, 3393))
    ok('countries with a case after the switch; countries reached', (sum(v[1] > 0 for v in LAND.values()), len(LAND)), (43, 53))
    ok('cases before: by country from 2010 and by year from May 2010', (sum(v[0] for v in LAND.values()), sum(y[2] for y in BEFORE)), (315, 306))
    ok('Angola', LAND['Angola'], (0, 142, '2018-01')); ok('Ghana', LAND['Ghana'], (0, 33, '2018-01'))
    d = DOSES; ok('doses: needed less shortfall is what was secured', (d['awarded as of February 2014, the baseline'] - d['shortfall'], d['confirmed as of June 2016']), (233, 233))
    ok('the biggest of the two givers in 2015', GIVERS['2015'], (363.15, 217.78)); ok('sums of the givers, within 0.02 of what is printed (rounded parts)', all(abs(sum(v[i] for v in GIVERS.values()) - z) < .021 for i, z in enumerate((6179.02, 4804.62))))
    ok('April 8 to April 12 to April 17', [(datetime.date(2016, 4, 12) - datetime.date(2016, 4, 8)).days, (SWITCH - datetime.date(2016, 4, 12)).days], [4, 5])
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
