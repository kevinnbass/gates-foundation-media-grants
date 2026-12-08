"""P1 pictures: the list of every media organisation with a grant dated 2025 or 2026, by year, in the look of
the placed GS5 card (Inter, warm paper, red), and the two-panel form (a redraw of GS5 beside the list). Every number comes from
input/values.json through the SPEC the builder passes in; nothing is typed onto the picture here. Renders with Playwright, fails on
overflow, on text outside the canvas or on two text elements that overlap, and writes elements.tsv (element, kind, text, source).

Changed for the public repository (each change listed in REPRODUCE.md): the Inter files are read from the repository's fonts/ folder
(the same files the figure was drawn with from the system's Inter package); the browser is Playwright's own Chromium unless
POSTED_CHROMIUM names an executable; TMPDIR is left to the caller when POSTED_TMPDIR is set."""
import os
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

INK, MUTED, RULE, RED, TINT, PAPER, SOFT = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#f8e1d8', '#f7f4ee', '#f3b6a6'
CLASS = {'News outlet': ('#C96442', 'circle', 'news outlet'), 'Journalism organisation': ('#3A6EA5', 'square', 'journalism organisation'),
         'Other media producer': ('#B8962E', 'diamond', 'other media producer')}   # validated palette (dataviz validator, light); shape as well as color


def fonts():
    root = Path(__file__).resolve().parents[3] / 'fonts'
    return ''.join(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b64encode((root / f"Inter-{n}.otf").read_bytes()).decode()}) format("opentype")}}'
                   for w, n in ((400, 'Regular'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')))


def marker(cat, size):
    color, shape, _ = CLASS[cat]
    r = {'circle': '50%', 'square': '2px', 'diamond': '2px'}[shape]
    rot = 'transform:rotate(45deg) scale(.82);' if shape == 'diamond' else ''
    return f'<span class="mk" style="width:{size}px;height:{size}px;background:{color};border-radius:{r};{rot}"></span>'


def legend_html(v):
    return '<div class="legend">' + ''.join(f'<span class="li">{marker(c, v["mk"])}<span data-el="legend{i}">{escape(CLASS[c][2])}</span></span>'
                                            for i, c in enumerate(CLASS)) + '</div>'


def list_html(spec, v, prefix=''):
    cols = []
    for ci, col in enumerate(spec['columns']):
        rows = []
        for li, (name, usd_text, n, cat, extra) in enumerate(col['lines']):
            ng = f'<span class="ng" data-el="{prefix}c{ci}l{li}_grants">{escape(n)}</span>' if n else ''
            ex = f' <span class="ex" data-el="{prefix}c{ci}l{li}_extra">{escape(extra)}</span>' if extra else ''
            rows.append(f'<div class="ln">{marker(cat, v["mk"])}<span class="nm"><span data-el="{prefix}c{ci}l{li}_name">{escape(name)}</span>{ex}</span>'
                        f'{ng}<span class="am" data-el="{prefix}c{ci}l{li}_usd">{escape(usd_text)}</span></div>')
        cols.append(f'<div class="col"><div class="ch"><div class="cy" data-el="{prefix}c{ci}_year">{escape(col["year"])}</div>'
                    f'<div class="cs" data-el="{prefix}c{ci}_head">{escape(col["head"])}</div></div><div class="lines">{"".join(rows)}</div></div>')
    return '<div class="cols">' + ''.join(cols) + '</div>'


def style(v):
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:{PAPER};color:{INK};font-family:"Card Inter"}}
.mk{{display:inline-block;flex:none;margin-right:{v['mkgap']}px}}
.legend{{display:flex;gap:22px;flex-wrap:wrap;font-size:{v['leg']}px;font-weight:600;margin-top:{v['legtop']}px;color:{INK}}}
.li{{display:flex;align-items:center}}
.cols{{display:grid;grid-template-columns:1fr 1fr;column-gap:{v['colgap']}px;flex:1;min-height:0}}
.col{{display:flex;flex-direction:column;min-height:0}}
.ch{{border-bottom:3px solid {INK};padding-bottom:{v['chpad']}px;margin-bottom:{v['chpad']}px}}
.cy{{font-size:{v['cy']}px;font-weight:800;letter-spacing:-.5px;color:{RED};line-height:1.05}}
.cs{{font-size:{v['cs']}px;font-weight:700;margin-top:3px;line-height:1.2}}
.lines{{display:flex;flex-direction:column;flex:1;justify-content:flex-start}}
.ln{{display:flex;align-items:center;font-size:{v['ln']}px;line-height:{v['lh']};border-bottom:1px solid {RULE};padding:{v['lnpad']}px 0}}
.nm{{flex:1;min-width:0;font-weight:600}} .ex{{font-weight:400;color:{MUTED};font-size:{v['ln'] - 2}px}}
.ng{{font-size:{v['ln'] - 3}px;color:{MUTED};margin:0 8px;white-space:nowrap}}
.am{{font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap;text-align:right;min-width:{v['amw']}px}}
footer{{border-top:2px solid {RULE};padding-top:{v['fpad']}px;margin-top:{v['ftop']}px;font-size:{v['foot']}px;line-height:1.32;color:{MUTED}}}
footer div:first-child{{color:{INK};font-weight:600}}
"""


def panel_list(spec, v):
    return f"""<div class="wrap" style="width:{v['W']}px;height:{v['H']}px;padding:{v['pad']}px;display:flex;flex-direction:column">
<h1 data-el="title" style="font-size:{v['h1']}px;font-weight:800;letter-spacing:-.6px;line-height:1.1">{escape(spec['title'])}</h1>
<div data-el="subtitle" style="font-size:{v['sub']}px;line-height:1.3;color:{INK};margin-top:8px">{escape(spec['subtitle'])}</div>
{legend_html(v)}
<div style="height:{v['gap']}px"></div>{list_html(spec, v)}
<footer>{''.join(f'<div data-el="foot{i}">{escape(f)}</div>' for i, f in enumerate(spec['foot']))}</footer></div>"""


def panel_card(card, v):
    rows = ''.join(f'<div class="crow"><div class="clab" data-el="card_row{i}_label">{escape(r[0])}</div><div class="cres"><div class="cnum" data-el="card_row{i}_num">{escape(r[1])}</div>'
                   f'<div class="cunit" data-el="card_row{i}_unit">{escape(r[2])}</div></div></div>' for i, r in enumerate(card['rows']))
    return f"""<div class="card" style="width:{v['CW']}px;height:{v['CH']}px;padding:{v['cpad']}px;display:flex;flex-direction:column">
<h1 data-el="card_head" style="font-size:{v['ch1']}px;font-weight:800;letter-spacing:-1px;line-height:1.08">{escape(card['head_black'])}<em data-el="card_head_red" style="font-style:normal;color:{RED};display:block;margin-top:6px">{escape(card['head_red'])}</em></h1>
<div style="display:grid;grid-template-columns:{v['blockw']}px minmax(0,1fr);column-gap:18px;flex:1;min-height:0;margin-top:{v['cgap']}px">
 <div style="background:{INK};color:#fff;border-radius:6px;padding:22px 18px;display:flex;flex-direction:column;justify-content:center">
  <div data-el="card_block_top" style="font-size:{v['btop']}px;font-weight:800;letter-spacing:1.5px;color:{SOFT};line-height:1.2">{escape(card['block_top'])}</div>
  <div data-el="card_block_big" style="font-size:{v['bbig']}px;font-weight:800;letter-spacing:-2px;line-height:1.02;margin-top:4px">{escape(card['block_big'])}</div>
  <div data-el="card_block_what" style="font-size:{v['bwhat']}px;font-weight:700;line-height:1.2;margin-top:12px">{escape(card['block_what'])}</div></div>
 <div style="display:flex;flex-direction:column;min-height:0">{rows}</div></div></div>"""


CARD_STYLE = """
.crow{display:flex;align-items:center;justify-content:space-between;flex:1;border-bottom:2px solid %s}
.crow:last-child{border-bottom:none}
.clab{font-size:%dpx;font-weight:800;letter-spacing:-.5px}
.cres{text-align:right;background:%s;padding:4px 14px;min-width:%dpx}
.cnum{font-size:%dpx;font-weight:800;letter-spacing:-2px;color:%s;font-variant-numeric:tabular-nums;line-height:1}
.cunit{font-size:%dpx;font-weight:800}
"""


def doc(body, v, extra=''):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{fonts()}{style(v)}{extra}</style></head><body style="width:{v['VW']}px;height:{v['VH']}px">{body}</body></html>"""


LAYOUT = """(dims) => {
  const bad = [];
  const [W, H] = dims;
  for (const w of document.querySelectorAll('.wrap, .card, .both')) {
    if (w.scrollHeight > w.clientHeight + 1 || w.scrollWidth > w.clientWidth + 1) bad.push('overflow: ' + w.className);
  }
  for (const l of document.querySelectorAll('.lines, .cols')) if (l.scrollHeight > l.clientHeight + 1) bad.push('list overflows down');
  const boxes = [];
  for (const e of document.querySelectorAll('[data-el]')) {
    for (const r of e.getClientRects()) {
      if (r.right > W + 0.5 || r.bottom > H + 0.5 || r.left < 0 || r.top < 0) bad.push('outside canvas: ' + e.dataset.el);
      boxes.push([e.dataset.el, r]);
    }
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, r] = boxes[i], [b, s] = boxes[j];
    if (a === b || a.startsWith(b) || b.startsWith(a)) continue;   // an element and its own child (card_head holds card_head_red)
    const ox = Math.min(r.right, s.right) - Math.max(r.left, s.left), oy = Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top);
    if (ox > 1 && oy > 1) bad.push('overlap: ' + a + ' / ' + b);
  }
  for (const n of document.querySelectorAll('.nm')) if (n.scrollWidth > n.clientWidth + 1) bad.push('name clipped: ' + n.textContent.slice(0, 30));
  return bad;
}"""


def render(html, vw, vh, dpr, out_png, sizes, here, sources, elements_name):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    (here / 'scratch').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=here / 'scratch', prefix='render-', ignore_cleanup_errors=True) as tmp:
        os.environ['TMPDIR'] = os.environ.get('POSTED_TMPDIR') or tmp
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
            page = b.new_page(viewport={'width': vw, 'height': vh}, device_scale_factor=dpr, offline=True)
            page.set_content(html)
            ok = page.evaluate("""async () => { for (const w of [400,600,700,800]) await document.fonts.load(w + ' 20px "Card Inter"'); await document.fonts.ready;
                                 return [400,600,700,800].every(w => document.fonts.check(w + ' 20px "Card Inter"')); }""")
            if not ok:
                raise SystemExit('FAIL: embedded Inter not applied')
            errs = page.evaluate(LAYOUT, [vw, vh])
            els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent])")
            png = page.screenshot(animations='disabled')
            b.close()
    if errs:
        raise SystemExit('FAIL: layout: ' + '; '.join(errs[:12]))
    with Image.open(BytesIO(png)) as im:
        if im.size != (round(vw * dpr), round(vh * dpr)):
            raise SystemExit(f'FAIL: size {im.size}')
        for w in sizes:
            im.resize((w, round(w * im.size[1] / im.size[0])), Image.Resampling.LANCZOS).save(here / out_png.replace('.png', f'_{w}.png'))
    (here / out_png).write_bytes(png)
    (here / out_png.replace('.png', '.html')).write_text(html, encoding='utf-8')
    with open(here / elements_name, 'w', encoding='utf-8') as f:
        f.write('element\tkind\ttext\tsource\n')
        for name, text in els:
            if name == 'card_head':   # the black part only; its red part is its own element
                text = text[:text.index(dict(els)['card_head_red'])]
            kind = ('title' if name in ('title',) else 'subtitle' if name == 'subtitle' else 'legend' if name.startswith('legend') else 'foot' if name.startswith('foot')
                    else 'column head' if name.endswith(('_year', '_head')) and not name.startswith('card') else 'organisation' if name.endswith('_name')
                    else 'dollars' if name.endswith('_usd') else 'grant count' if name.endswith('_grants') else 'note on line' if name.endswith('_extra') else 'card')
            f.write('\t'.join([name, kind, ' '.join(text.split()), sources.get(name, 'wording (no figure)')]) + '\n')
    print(f'render ok: {out_png} {round(vw * dpr)} x {round(vh * dpr)}; {len(els)} text elements, none overlapping, none outside; {elements_name} written')
