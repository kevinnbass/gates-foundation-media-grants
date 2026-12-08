"""build.py: the combined figure of six grant pages, each with one red underline (posted as GQ1).

Reads input/record_as_drawn.tsv (every word set in type comes from it), input/six.json (order and marked words), the six crops of
the foundation's grant pages in input/crops/ (the browser's own pixels, cut from the page captures named in input/pages.tsv) and
input/marks.json (the underline boxes, placed from the rectangles of the marked words the page itself reported, not by eye).

Run from the repository root:
  python3 -I -B posted/GQ1-six-grants-in-the-foundations-own-words/build/build.py --out <folder> [--page-only]
Writes <folder>/S1..S6/crop_marked_all.png (each crop with its underline) and <folder>/figure.html; without --page-only also
figure.png, figure_1200.png, figure_560.png and elements.tsv, rendered with Playwright's Chromium (or the executable named by
POSTED_CHROMIUM) with every request other than local files refused.

Changed for the public repository (each change listed in REPRODUCE.md): the combined figure only (the six single-page figures are not
built); the crops and underline boxes are read from input/ in place of the saved pages (which are not published); the page embeds the
repository's fonts (Inter and Noto Serif, the families it names) in place of the system's; the crops are referenced as S<n>/ beside
the page in place of ../S<n>/; output folder and --page-only; the elements table names the page address in place of a saved-page
folder.
"""
import csv, html, json, os, pathlib, sys
from base64 import b64encode

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
INPUT = HERE.parent / 'input'
FONTS = HERE.parents[2] / 'fonts'
OUT = None   # set from --out
DSF = 2                                   # device scale of the screenshots
CROP_X0, CROP_X1 = 30, 1250               # CSS px: the page's content column, logo to the amount column
PAD_BOTTOM = 26                           # CSS px under the first row of the field grid
RED = (214, 32, 24)
UL_TOP = 0.86                             # underline top at 86% of the word box height (under the descenders)
UL_THICK, UL_THICK_ALL = 4.5, 6.0         # CSS px thick: on the single screenshots; on the combined figure (shown at half size)
PAPER, INK, MUTED, RULE, ACCENT = '#f7f4ee', '#1b211e', '#5a625e', '#d8d2c4', '#d62018'
MONTH_ABBR = {'January': 'Jan.', 'February': 'Feb.', 'March': 'March', 'April': 'April', 'May': 'May', 'June': 'June',
              'July': 'July', 'August': 'Aug.', 'September': 'Sept.', 'October': 'Oct.', 'November': 'Nov.', 'December': 'Dec.'}


def record():
    rows = list(csv.DictReader((INPUT / 'record_as_drawn.tsv').open(encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
    return {r['id']: r['value'] for r in rows}


def font_css():
    """The families the page names, from the repository's fonts/ folder (the same files as the system's Inter and Noto Serif)."""
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-Bold.otf', 700, 'otf'),
                             ('Inter', 'Inter-ExtraBold.otf', 800, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}')}}")
    return ''.join(out)


def saved_day(utc):
    """2026-12-07T18:25:02Z -> Dec. 7, 2026"""
    y, m, d = utc[:10].split('-')
    names = list(MONTH_ABBR)
    return f'{MONTH_ABBR[names[int(m) - 1]]} {int(d)}, {y}'


def mark_rects(lay, phrase):
    """Rectangles (CSS px, page coordinates) of the marked words, one per line, from the page's own word boxes."""
    text = lay['purpose_text']
    i = text.find(phrase)
    if i < 0 or text.find(phrase, i + 1) >= 0:
        sys.exit(f'phrase not found exactly once in the page purpose: {phrase}')
    j = i + len(phrase)
    lines = {}
    for w in lay['purpose_words']:
        s, e = w['start'], w['start'] + len(w['word'])
        if s >= i and e <= j:
            for r in w['rects']:
                k = round(r['y'], 1)
                L = lines.setdefault(k, [r['x'], r['x'] + r['w'], r['y'], r['h']])
                L[0], L[1] = min(L[0], r['x']), max(L[1], r['x'] + r['w'])
        elif s < j and e > i:
            sys.exit(f'phrase cuts a word: {w["word"]}')
    words = ' '.join(w['word'] for w in lay['purpose_words'] if w['start'] >= i and w['start'] + len(w['word']) <= j)
    if words != ' '.join(phrase.split()):
        sys.exit(f'word boxes do not spell the phrase: {words!r}')
    return [{'x0': v[0], 'x1': v[1], 'y': v[2], 'h': v[3]} for k, v in sorted(lines.items())]


def crop_box(lay):
    first_row = [f for f in lay['fields'] if f['label'] in ('Division', 'Date', 'Region Served', 'Committed amount')]
    y1 = max(f['box']['y'] + f['box']['h'] for f in first_row) + PAD_BOTTOM
    return CROP_X0, 0, CROP_X1, y1


def render(html_path, png_path, width):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=os.environ.get('POSTED_CHROMIUM') or None)
        ctx = b.new_context(viewport={'width': width, 'height': 800}, device_scale_factor=1)
        page = ctx.new_page()
        refused = []
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file:')
                   else (refused.append(route.request.url), route.abort()))
        page.goto(pathlib.Path(html_path).resolve().as_uri(), wait_until='load')
        page.wait_for_timeout(300)
        page.screenshot(path=str(png_path), full_page=True)
        b.close()
    if refused:
        sys.exit(f'figure asked for the network: {refused[:3]}')


def copies(png):
    im = Image.open(png)
    for w in (1200, 560):
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(png.with_name(f'figure_{w}.png'))
    return im.size


def esc(s):
    return html.escape(s, quote=False)


def write_elements(path, rows):
    with path.open('w', encoding='utf-8') as f:
        f.write('element_id\tkind\ttext\trecord_id\ttable_row\tsaved_page\n')
        for r in rows:
            assert not any('\t' in str(c) or '\n' in str(c) for c in r), r
            f.write('\t'.join(str(c) for c in r) + '\n')


def build_one(rec, s):
    """Draw the underline on the crop of page S<n> (input/crops/S<n>.png) from its boxes in input/marks.json."""
    n, gid, phrase = s['n'], s['grant_id'], s['mark']
    k = f'S{n}'
    assert rec[f'{k}.mark'] == phrase and rec[f'{k}.grant_id'] == gid
    m = json.loads((INPUT / 'marks.json').read_text(encoding='utf-8'))[k]
    assert m['grant_id'] == gid and m['phrase'] == phrase
    o = OUT / k
    o.mkdir(parents=True, exist_ok=True)
    crop = Image.open(INPUT / 'crops' / f'{k}.png').convert('RGB')
    im = crop.copy()
    dr = ImageDraw.Draw(im)
    for seg in m['underline_px_in_crop']:
        dr.rectangle(seg, fill=RED)
    im.save(o / 'crop_marked_all.png')
    print(k, gid, 'crop', crop.size, 'underline lines', len(m['underline_px_in_crop']))
    return {'k': k, 'crop': crop}


def build_all(rec, six, built):
    o = OUT
    o.mkdir(parents=True, exist_ok=True)
    W = 2625
    kicker = 'GATES FOUNDATION GRANTS TO MEDIA ORGANISATIONS · IN ITS OWN WORDS'
    title = "Six grants to media organisations, as the Gates Foundation's own pages describe them"
    n_all = rec['T.n_media_grants']
    y0, y1 = rec['T.six_first_year'], rec['T.six_last_year']
    saved = saved_day(rec['S1.saved'])
    sub = (f"Six of the {n_all} grants to media organisations on the foundation's list of committed grants (by my count), "
           f"dated {y0} to {y1}, chosen for the plainest words. Each is a screenshot of the foundation's own grant page, "
           f"saved {saved}; the red underlines are added.")
    foot1 = rec['O.foot1'] + ' ' + rec['O.foot2']
    src = ("Source: Bill & Melinda Gates Foundation, committed grants (gatesfoundation.org/about/committed-grants), "
           "the six grant pages, each address under its screenshot. The " + n_all + " grants: " + rec['O.repo'] +
           "; which grantees are media organisations is the author's classification. Draft, not checked by a person.")
    els = [('ALL.kicker', 'kicker', kicker, 'build', '', ''),
           ('ALL.title', 'title', title, 'brief', '', ''),
           ('ALL.sub', 'subtitle', sub, 'T.n_media_grants; T.six_first_year; T.six_last_year; S1.saved', 'grants.tsv (all rows)', ''),
           ('ALL.foot1', 'foot', foot1, 'O.foot1; O.foot2', '', ''),
           ('ALL.source', 'source line', src, 'O.repo; T.n_media_grants', '', '')]
    cells = []
    for s, b in zip(six, built):
        k, n, gid = b['k'], s['n'], s['grant_id']
        org = rec[f'{k}.org_table']
        amt, date = rec[f'{k}.amount_page'], rec[f'{k}.date_page']
        gp = rec[f'{k}.grantee_page']
        if k == 'S1':
            note = f'Grantee on the page: {gp}, a U.S. nonprofit in Washington'
            note_rec = f'{k}.grantee_page; O.tgorg_us; {k}.location_page'
        else:
            note = f'Grantee on the page: {gp}'
            note_rec = f'{k}.grantee_page'
        line1 = f'{org}'
        line1b = f'{amt} committed, {date}'
        addr = rec[f'{k}.address'].replace('https://', '')
        tr = f'grants.tsv row {gid}'
        sp = rec[f'{k}.address']
        els += [(f'ALL.{k}.num', 'cell number', str(n), 'six.json', '', ''),
                (f'ALL.{k}.org', 'cell label', line1, f'{k}.org_table', tr + ' organisation_on_figure', ''),
                (f'ALL.{k}.amtdate', 'cell label', line1b, f'{k}.amount_page; {k}.date_page', tr + ' amount_usd, date_committed', sp),
                (f'ALL.{k}.note', 'cell label', note, note_rec, tr + ' grantee_as_listed', sp),
                (f'ALL.{k}.img', 'screenshot crop', f'{k}/crop_marked_all.png', f'{k}.address', tr, sp),
                (f'ALL.{k}.mark', 'red underline', s['mark'], f'{k}.mark', tr + ' purpose', sp),
                (f'ALL.{k}.addr', 'cell source', addr, f'{k}.address', tr, sp)]
        cells.append((k, n, line1, line1b, note, addr, b['crop'].size))
    colw = (W - 2 * 80 - 70) // 2
    cell_html = []
    for k, n, l1, l1b, note, addr, (cw, ch) in cells:
        cell_html.append(f"""<div class="cell">
<div class="lab"><span class="num" data-el="ALL.{k}.num">{n}</span><span class="org" data-el="ALL.{k}.org">{esc(l1)}</span></div>
<div class="amt" data-el="ALL.{k}.amtdate">{esc(l1b)}</div>
<div class="note" data-el="ALL.{k}.note">{esc(note)}</div>
<div class="shot"><img src="{k}/crop_marked_all.png" style="width:{colw}px;height:{round(ch * colw / cw)}px" alt=""></div>
<div class="addr" data-el="ALL.{k}.addr">{esc(addr)}</div>
</div>""")
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{font_css()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;background:{PAPER};color:{INK};font-family:Inter,Arial,sans-serif}}
.wrap{{padding:70px 80px 60px 80px}}
.kicker{{font-size:28px;font-weight:800;letter-spacing:3px;color:{ACCENT}}}
h1{{font-family:'Noto Serif',Georgia,serif;font-size:76px;line-height:1.08;font-weight:700;letter-spacing:-1px;margin-top:18px;max-width:2300px}}
.sub{{font-size:33px;line-height:1.4;color:#39413d;margin-top:22px;max-width:2300px}}
.grid{{display:grid;grid-template-columns:{colw}px {colw}px;column-gap:70px;row-gap:56px;margin-top:52px}}
.cell{{display:flex;flex-direction:column}}
.lab{{display:flex;align-items:center;gap:20px;border-top:6px solid {INK};padding-top:16px}}
.num{{font-size:40px;font-weight:800;color:#fff;background:{ACCENT};min-width:56px;height:56px;border-radius:28px;display:inline-flex;align-items:center;justify-content:center}}
.org{{font-size:48px;font-weight:800;letter-spacing:-0.8px;white-space:nowrap}}
.amt{{font-size:38px;font-weight:700;color:{INK};margin:6px 0 0 76px;white-space:nowrap}}
.note{{font-size:27px;color:{MUTED};margin:6px 0 16px 76px;white-space:nowrap}}
.shot{{border:2px solid {RULE};background:#fff}}
.shot img{{display:block}}
.addr{{font-size:22px;color:{MUTED};margin-top:10px}}
.foot{{margin-top:56px;border-top:3px solid {INK};padding-top:22px}}
.foot .f1{{font-size:32px;font-weight:700;line-height:1.35}}
.foot .src{{font-size:24px;color:{MUTED};line-height:1.45;margin-top:14px}}
</style></head><body><div class="wrap">
<div class="kicker" data-el="ALL.kicker">{esc(kicker)}</div>
<h1 data-el="ALL.title">{esc(title)}</h1>
<div class="sub" data-el="ALL.sub">{esc(sub)}</div>
<div class="grid">{''.join(cell_html)}</div>
<div class="foot"><div class="f1" data-el="ALL.foot1">{esc(foot1)}</div><div class="src" data-el="ALL.source">{esc(src)}</div></div>
</div></body></html>"""
    (o / 'figure.html').write_text(doc, encoding='utf-8')
    if PAGE_ONLY:
        print('page written: figure.html (no browser)')
        return
    render(o / 'figure.html', o / 'figure.png', W)
    size = copies(o / 'figure.png')
    write_elements(o / 'elements.tsv', els)
    print('ALL figure', size)


PAGE_ONLY = False


def main():
    global OUT, PAGE_ONLY
    if '--out' not in sys.argv:
        raise SystemExit('usage: build.py --out <folder> [--page-only]')
    OUT = pathlib.Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
    PAGE_ONLY = '--page-only' in sys.argv
    rec = record()
    six = json.loads((INPUT / 'six.json').read_text(encoding='utf-8'))['six']
    built = [build_one(rec, s) for s in six]
    build_all(rec, six, built)


if __name__ == '__main__':
    main()
