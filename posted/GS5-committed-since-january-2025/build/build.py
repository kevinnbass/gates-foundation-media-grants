"""P1: the list of every media organisation with a grant dated 2025 or 2026, by year (list_panel.png, 2625 x 3000), and the two-panel
form beside a redraw of the GS5 card (two_panels.png, 4000 x 2250, posted as GS5). Every number is read from input/values.json, which
derive.py counts from data/committed/.
Run from the repository root:
  python3 -I -B posted/GS5-committed-since-january-2025/build/build.py --out <folder> [--page-only] [--fault figure|name]
Changed for the public repository (each change listed in REPRODUCE.md): values from input/values.json in place of the original
recount; the second route (another table of the same lines, compared line for line) is replaced by derive.py and
reproduce_posted.py; output folder and --page-only (write the two pages, no browser)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import listlib as L  # noqa: E402

V = json.load(open(ROOT / 'input' / 'values.json', encoding='utf-8'))['values']
def d(n): return f'${n:,}'
def org_count(c): return V[f'P1 organisations {c}']

def spec(fault=None):
    cols, src = [], {}
    for ci, y in enumerate(('2025', '2026')):
        P = V['P1'][y]
        lines = []
        for li, (org, usd, n, cat) in enumerate(P['lines']):
            lines.append([org, d(usd), f'{n} grants' if n > 1 else '', cat, '(not the BBC)' if org == 'BBC Media Action' else ''])
            src[f'c{ci}l{li}_name'] = f'grants.tsv organisation_on_figure={org} (class {cat})'
            src[f'c{ci}l{li}_usd'] = f'facts.tsv year.{y}.line.{li + 1}.usd = {usd}'
            if n > 1: src[f'c{ci}l{li}_grants'] = f'count of grants.tsv rows, organisation_on_figure={org}, date_committed {y}-* = {n}'
        cols.append({'year': y + (' (to Dec. 1)' if y == '2026' else ''), 'head': f"{d(P['total'])} committed, {P['grants']} grants, {P['organisations']} organisations", 'lines': lines})
        src[f'c{ci}_year'] = f'date_committed {y}-*' + ('; the list is dated 1 December 2026' if y == '2026' else '')
        src[f'c{ci}_head'] = f"recount P1 {y} total / grants / organisations = {P['total']} / {P['grants']} / {P['organisations']}"
    if fault == 'figure':
        cols[0]['lines'][0][1] = cols[0]['lines'][0][1][:-1] + str((int(cols[0]['lines'][0][1][-1]) + 1) % 10)
    if fault == 'name':
        cols[1]['lines'][0][0] = 'Gates Media Partners'
    s = {'title': f"The {V['since 2025 organisations']} media organisations, by the year of the grant",
         'subtitle': (f"Every media organisation with a grant dated 2025 or 2026 on the Gates Foundation's list of committed grants, largest first in each year, "
                      f"with the dollars committed that year. By my count: {org_count('News outlet')} news outlets, {org_count('Journalism organisation')} journalism "
                      f"organisations, {org_count('Other media producer')} other media producers."),
         'columns': cols,
         'foot': [f"An organisation with grants in both years appears under each ({V['P1 organisations in both years']} do). "
                  "BBC Media Action is the BBC's international development charity, a separate body from the broadcaster.",
                  "Commitments are promises that can be paid over years, not payments. A grant record shows money and its stated purpose, not what anyone published.",
                  "Source: Bill & Melinda Gates Foundation, Committed Grants (gatesfoundation.org/about/committed-grants), list updated 1 December 2026. "
                  "Tables: github.com/kevinnbass/gates-foundation-media-grants; which grantees are news outlets is the author's classification; draft, not checked by a person."]}
    src.update({'title': 'recount since 2025 organisations = 51', 'subtitle': 'recount P1 organisations News outlet / Journalism organisation / Other media producer = 31 / 8 / 12',
                'foot0': 'recount P1 organisations in both years = 10; since_2025_list.tsv also_in_the_other_year', 'foot1': 'wording of the O figures', 'foot2': 'source line of the O figures'})
    card = {'head_black': (f"The commitments did not stop in 2024. Since January 2025 the Gates Foundation has committed {d(V['since 2025 total'])} to "
                           f"{V['since 2025 organisations']} media organisations in {V['since 2025 grants']} grants, by my count."),
            'head_red': f"{V['since 2025 dated 2026']} of those grants are dated 2026, the latest in {V['latest month name'].split()[0]}.",
            'block_top': 'SINCE JANUARY', 'block_big': '2025', 'block_what': f"grants to media organisations, the latest in {V['latest month name']}",
            'rows': [('Dollars committed', d(V['since 2025 total']), 'committed'), ('Media organisations', str(V['since 2025 organisations']), 'organisations'),
                     ('Grants', str(V['since 2025 grants']), 'grants'), ('Of them dated 2026', str(V['since 2025 dated 2026']), 'grants')]}
    src.update({'card_head': 'recount since 2025 total / organisations / grants', 'card_head_red': 'recount since 2025 dated 2026 = 30; latest month 2026-11',
                'card_block_what': 'recount latest month = 2026-11', 'card_row0_num': 'recount since 2025 total = 58129020', 'card_row1_num': 'recount since 2025 organisations = 51',
                'card_row2_num': 'recount since 2025 grants = 64', 'card_row3_num': 'recount since 2025 dated 2026 = 30'})
    return s, card, src

LIST_V = {'VW': 875, 'VH': 1000, 'W': 875, 'H': 1000, 'pad': 30, 'h1': 28, 'sub': 14.5, 'leg': 13.5, 'legtop': 8, 'mk': 10, 'mkgap': 7, 'gap': 12, 'colgap': 26,
          'chpad': 5, 'cy': 25, 'cs': 13, 'ln': 14.0, 'lh': 1.12, 'lnpad': 2.0, 'amw': 86, 'fpad': 6, 'ftop': 8, 'foot': 10.6}
TWO_V = {'VW': 2000, 'VH': 1125, 'W': 1060, 'H': 985, 'pad': 0, 'h1': 30, 'sub': 15, 'leg': 14, 'legtop': 8, 'mk': 10, 'mkgap': 7, 'gap': 10, 'colgap': 24,
         'chpad': 6, 'cy': 28, 'cs': 15, 'ln': 16.4, 'lh': 1.1, 'lnpad': 2.2, 'amw': 100, 'fpad': 6, 'ftop': 6, 'foot': 12,
         'CW': 800, 'CH': 985, 'cpad': 0, 'ch1': 34, 'cgap': 22, 'blockw': 212, 'btop': 20, 'bbig': 64, 'bwhat': 22}

def two_html(s, card, v):
    list_part = L.panel_list({**s, 'foot': []}, v).replace('<footer></footer>', '')
    css = L.CARD_STYLE % (L.RULE, 25, L.TINT, 340, 58, L.RED, 18)
    body = f"""<div class="both" style="width:2000px;height:1125px;padding:36px 40px 18px;display:flex;flex-direction:column">
<div style="display:flex;gap:60px;flex:1;min-height:0">{L.panel_card(card, v)}<div style="flex:1;min-width:0;border-left:3px solid {L.RULE};padding-left:30px">{list_part}</div></div>
<footer>{''.join(f'<div data-el="foot{i}">{L.escape(f)}</div>' for i, f in enumerate(s['foot']))}</footer></div>"""
    return L.doc(body, v, css)

if __name__ == '__main__':
    out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else None
    if out is None:
        raise SystemExit('usage: build.py --out <folder> [--page-only] [--fault figure|name]')
    out.mkdir(parents=True, exist_ok=True)
    fault = sys.argv[sys.argv.index('--fault') + 1] if '--fault' in sys.argv else None
    s, card, src = spec(fault)
    two_v = dict(TWO_V); two_v['W'] = 2000 - 80 - 800 - 60 - 33
    if '--page-only' in sys.argv:
        (out / 'list_panel.html').write_text(L.doc(L.panel_list(s, LIST_V), LIST_V), encoding='utf-8')
        (out / 'two_panels.html').write_text(two_html(s, card, two_v), encoding='utf-8')
        print('pages written: list_panel.html, two_panels.html (no browser)')
        sys.exit(0)
    if fault:   # a planted fault must be caught by check.py, not here: write the faulty elements only
        L.render(L.doc(L.panel_list(s, LIST_V), LIST_V), 875, 1000, 3, f'scratch_fault_{fault}.png', [], out, src, f'elements_fault_{fault}.tsv')
        sys.exit(0)
    L.render(L.doc(L.panel_list(s, LIST_V), LIST_V), 875, 1000, 3, 'list_panel.png', [1200, 560], out, src, 'elements_list_panel.tsv')
    L.render(two_html(s, card, two_v), 2000, 1125, 2, 'two_panels.png', [1600, 560], out, src, 'elements_two_panels.tsv')
