"""The four overview SPECs, every number read by key from the values the figure's derive.py writes (input/values.json, with the keys of the
original recount). Imported by build/build.py. Only the SPEC of this folder's figure is called."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
V = json.load(open(ROOT / 'input' / 'values.json', encoding='utf-8'))['values']
def d(n): return f'${n:,}'
KICK = 'Gates Foundation grants committed to media organisations, 1997 to 2026'
SUB = "Committed by the Gates Foundation to media organisations, from the foundation's own list of committed grants; classes by my count"
FOOT = ['Commitments are promises that can be paid over years, not payments. A grant record shows money and its stated purpose, not what anyone published.',
        'Source: Bill & Melinda Gates Foundation, Committed Grants (gatesfoundation.org/about/committed-grants), list updated 1 December 2026. '
        "Tables: github.com/kevinnbass/gates-foundation-media-grants; which grantees are news outlets is the author's classification; draft, not checked by a person."]
COUNTRY = {'US': 'United States', 'UK': 'United Kingdom'}
CLS = ['News outlet', 'Journalism organisation', 'Other media producer']

def O1():
    top = V['S1 top ten']
    bars = [{'label': r[1], 'value': r[2], 'value_text': d(r[2]), 'note': f'{r[3]} grants, {r[4]} to {r[5]}'} for r in top]
    src = {'title': 'values S1 top ten #1 (organisations.tsv rank 1 among News outlet)'}
    for i, r in enumerate(top):
        src[f'bar{i}_label'] = f'organisations.tsv organisation={r[1]} (category News outlet)'
        src[f'bar{i}_value'] = f'organisations.tsv organisation={r[1]}, total_usd = {r[2]} (recount O1 #{i + 1}, two routes)'
        src[f'bar{i}_note'] = f'organisations.tsv organisation={r[1]}, grants / first_year / last_year'
    src['note0'] = 'grants.tsv grant_id=OPP439 (amount_usd 9985021, date_committed 1999-12, purpose); organisations.tsv organisation=Cascade PBS (Crosscut) total_usd 11750016; wording placed exactly'
    return {'kicker': KICK, 'title': f'More is committed to NPR than to any other news outlet: {d(top[0][2])}',
            'subtitle': SUB + f". The ten news outlets with the most committed, grants dated {V['S1 first year']} to {V['S1 last year']}, list as of 1 December 2026.",
            'bars': bars,
            'notes': ['Cascade PBS: $9,985,021 of its $11,750,016 is one December 1999 grant "to support a public television\'s conversion to digital broadcasting".'],
            'foot': FOOT, 'vars': {'labw': 430, 'reserve': 230, 'barh': 52}}, src

def O2():
    bars, src = [], {}
    for i, c in enumerate(CLS):
        name = {'News outlet': 'News outlets', 'Journalism organisation': 'Journalism organisations', 'Other media producer': 'Other media producers'}[c]
        bars.append({'label': name, 'value': V[f'O2 {c} usd'], 'value_text': d(V[f'O2 {c} usd'])})
    import csv
    rows = {r[0]: r for r in csv.reader(open(ROOT / 'numbers_for_owner.tsv'), delimiter='\t')}
    for i, c in enumerate(CLS):
        n_org, n_gr = int(rows[f'O2 {c} organisations'][1]), int(rows[f'O2 {c} grants'][1])
        bars[i]['note'] = f'{n_org} organisations, {n_gr} grants'
        src[f'bar{i}_label'] = f'grants.tsv / organisations.tsv category={c}'
        src[f'bar{i}_value'] = f'sum of grants.tsv amount_usd where category={c} = {V[f"O2 {c} usd"]} (recount O2, three routes, README)'
        src[f'bar{i}_note'] = f'organisations.tsv rows / grants.tsv rows where category={c}'
    src['title'] = 'recount O2 total usd and O2 News outlet usd'
    src['note0'] = 'organisations.tsv organisation=BBC Media Action (category Other media producer) and organisation=BBC (News outlet)'
    bbcma = int(rows['O2 BBC Media Action'][1]); bbc = int(rows['O2 BBC (the corporation)'][1])
    return {'kicker': KICK, 'title': f"Of {d(V['O2 total usd'])} committed to media organisations, {d(V['O2 News outlet usd'])} is to news outlets",
            'subtitle': SUB + f". All three classes: {V['O2 total grants']} grants to {V['O2 total organisations']} organisations, grants dated 1997 to 2026, list as of 1 December 2026.",
            'bars': bars,
            'notes': [f'BBC Media Action ({d(bbcma)}, the largest of the 184 organisations) is in other media producers. It is the BBC\'s international development charity, a separate body from the broadcaster; '
                      f'the BBC itself is among the news outlets, with {d(bbc)}.'],
            'foot': FOOT, 'vars': {'labw': 420, 'reserve': 250, 'barh': 120, 'lab': 32, 'val': 36, 'note': 24}}, src

def O3():
    by = V['O3 by year']; years = sorted(by)
    bars, src = [], {}
    for i, y in enumerate(years):
        t = by[y]['total']
        bars.append({'label': y + (' (to Dec. 1)' if y == '2026' else ''), 'value': t, 'value_text': d(t), 'segments': [(c, by[y][c]) for c in CLS]})
        src[f'bar{i}_label'] = f'grants.tsv date_committed {y}-*'
        src[f'bar{i}_value'] = f'sum of grants.tsv amount_usd where date_committed starts {y} = {t} (recount O3 {y}, three routes)'
    big = V['O3 largest year']
    src['title'] = f'recount O3 dated 2016 or later; O2 total usd'
    src['note0'] = f'recount O3 largest year {big}; grants.tsv grant_id=OPP1017359 amount_usd (BBC Media Action, 2010-12)'
    return {'kicker': KICK, 'title': f"Most of it is recent: {d(V['O3 dated 2016 or later'])} of {d(V['O2 total usd'])} is in grants dated 2016 or later",
            'subtitle': SUB + '. Each bar is one year of the grant date, 1997 to 2026; 2026 runs to 1 December, the date of the list.',
            'legend': [('News outlet', 'News outlets'), ('Journalism organisation', 'Journalism organisations'), ('Other media producer', 'Other media producers')],
            'bars': bars, 'notes': [f'The largest year is {big[0]}: {d(big[1])}. Most of 2010 is one grant of {d(V["O3 2010 BBC Media Action grant"])} to BBC Media Action, the BBC\'s international development charity, a separate body from the broadcaster.'], 'foot': FOOT,
            'vars': {'title': 56, 'sub': 25, 'labw': 210, 'reserve': 190, 'barh': 24, 'lab': 21, 'val': 21, 'gap': 8, 'plot_top': 14, 'note': 21}}, src

def O4():
    rows = V['O4 by country'][:12]
    bars, src = [], {}
    for i, (k, v, n, pct) in enumerate(rows):
        bars.append({'label': COUNTRY.get(k, k), 'value': v, 'value_text': d(v), 'note': f'{n} outlet' + ('s' if n != 1 else '')})
        src[f'bar{i}_label'] = f'organisations.tsv country={k} (category News outlet)'
        src[f'bar{i}_value'] = f'sum of organisations.tsv total_usd where country={k} and category News outlet = {v} (recount O4 {k}, two routes)'
        src[f'bar{i}_note'] = f'count of organisations.tsv rows where country={k} and category News outlet = {n}'
    us = rows[0]
    src['title'] = 'recount O4 US and O4 US pct'
    return {'kicker': KICK, 'title': f'{us[3]}% of what is committed to news outlets, {d(us[1])}, is to {us[2]} outlets based in the United States',
            'subtitle': SUB + f". News outlets only ({d(V['O2 News outlet usd'])} in all), the twelve countries with the most of {V['O4 countries']}; grants dated {V['O4 news first year']} to {V['O4 news last year']}, list as of 1 December 2026.",
            'bars': bars, 'foot': ["The country is where the organisation is based, one per organisation, not where the grant's work is done."] + FOOT,
            'vars': {'labw': 330, 'reserve': 250, 'barh': 44}}, src
