"""Overview figures: one bar chart per figure, the family look of the posted
figure (Noto Serif Bold title, Inter text, warm paper, terracotta), type half again as large. Each out/O<n>/build.py holds its
SPEC (every number taken from input/values.json by key) and calls build(). Renders 3000 x 3000 figure.png plus 1200 and 560 copies with
Playwright, fails on overflow, on text outside the canvas or on two text elements that overlap, and writes elements.tsv (element,
kind, text, source cell) so that every text element can be checked. Fonts are read from the repository's fonts/ folder.

Changed for the public repository (each change listed in REPRODUCE.md): FONTS is the repository's fonts/ folder; build() takes an output
folder (made if missing) and page_only (write the page and stop, no browser); the browser is Playwright's own Chromium unless POSTED_CHROMIUM names an
executable; TMPDIR is left to the caller when POSTED_TMPDIR is set."""
import json, os, sys
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

FONTS = Path(__file__).resolve().parents[3] / 'fonts'
PAPER, INK, INK2, MUTED, RULE, ACCENT = '#FAF9F5', '#141413', '#4A4843', '#656157', '#E1DCD0', '#9A3E20'
HUE = '#C96442'                        # the posted figure's news-outlet terracotta: the one hue of O1, O2, O4
CLASS_COLORS = {'News outlet': '#C96442', 'Journalism organisation': '#3A6EA5', 'Other media producer': '#B8962E'}  # validated (dataviz validator, light, surface #FAF9F5)


def font_css():
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf'), ('Noto Serif', 'NotoSerif-Regular.ttf', 400, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


def html_doc(spec):
    v = {'title': 64, 'sub': 27, 'lab': 28, 'val': 28, 'note': 22, 'foot': 19, 'labw': 380, 'reserve': 250, 'gap': 10, 'kick': 20}
    v.update(spec.get('vars', {}))
    vmax = max(b['value'] for b in spec['bars'])
    rows = []
    for i, b in enumerate(spec['bars']):
        frac = b['value'] / vmax
        if b.get('segments'):
            tot = sum(x[1] for x in b['segments'])
            segs = ''.join(f'<div class="seg" style="width:{100 * x[1] / tot:.4f}%;background:{CLASS_COLORS[x[0]]}"></div>' for x in b['segments'] if x[1])
            bar = f'<div class="bar stack" style="width:calc((100% - {v["reserve"]}px) * {frac:.6f})">{segs}</div>'
        else:
            bar = f'<div class="bar" style="width:calc((100% - {v["reserve"]}px) * {frac:.6f});background:{HUE}"></div>'
        note = f'<div class="rnote" data-el="bar{i}_note">{escape(b["note"])}</div>' if b.get('note') else ''
        rows.append(f'<div class="row"><div class="lab"><div class="lname" data-el="bar{i}_label">{escape(b["label"])}</div>{note}</div>'
                    f'<div class="track">{bar}<div class="val" data-el="bar{i}_value">{escape(b["value_text"])}</div></div></div>')
    legend = ''
    if spec.get('legend'):
        legend = '<div class="legend">' + ''.join(f'<span class="li"><span class="sw" style="background:{CLASS_COLORS[k]}"></span><span data-el="legend{i}">{escape(t)}</span></span>'
                                                  for i, (k, t) in enumerate(spec['legend'])) + '</div>'
    notes = ''.join(f'<div class="pnote" data-el="note{i}">{escape(n)}</div>' for i, n in enumerate(spec.get('notes', [])))
    foot = ''.join(f'<div data-el="foot{i}">{escape(f)}</div>' for i, f in enumerate(spec['foot']))
    style = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:'Inter'}}
.wrap{{width:1500px;height:1500px;padding:44px 60px 26px;display:flex;flex-direction:column}}
.kick{{font-size:{v['kick']}px;font-weight:600;letter-spacing:2.2px;color:{ACCENT};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;font-size:{v['title']}px;line-height:1.12;letter-spacing:-0.6px;margin-top:12px}}
.sub{{font-size:{v['sub']}px;line-height:1.32;color:{INK2};margin-top:16px}}
.legend{{display:flex;gap:34px;margin-top:18px;font-size:{v['lab'] - 2}px;font-weight:600;color:{INK}}}
.li{{display:flex;align-items:center;gap:10px}} .sw{{width:26px;height:26px;border-radius:4px;display:inline-block}}
.plot{{flex:1;display:flex;flex-direction:column;justify-content:space-around;margin-top:{v.get('plot_top', 26)}px;border-left:2px solid {INK};min-height:0;margin-left:{v['labw']}px;position:relative}}
.row{{display:flex;align-items:center;margin-left:-{v['labw']}px}}
.lab{{width:{v['labw']}px;padding-right:18px;text-align:right}}
.lname{{font-size:{v['lab']}px;font-weight:600;line-height:1.12}}
.rnote{{font-size:{v['note']}px;color:{MUTED};margin-top:3px;line-height:1.15}}
.track{{flex:1;display:flex;align-items:center;min-width:0}}
.bar{{height:{v.get('barh', 40)}px;border-radius:0 4px 4px 0;flex:none}}
.stack{{display:flex;gap:2px;background:{PAPER}}} .seg{{height:100%}} .stack .seg:last-child{{border-radius:0 4px 4px 0}}
.val{{font-size:{v['val']}px;font-weight:700;margin-left:{v['gap']}px;white-space:nowrap;font-variant-numeric:tabular-nums}}
.pnote{{font-size:{v['note'] + 2}px;color:{INK2};margin-top:14px;line-height:1.3}}
footer{{margin-top:18px;padding-top:12px;border-top:2px solid {RULE};font-size:{v['foot']}px;line-height:1.36;color:{MUTED}}}
footer div:first-child{{color:{INK};font-weight:600}}
"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body><div class="wrap">
<div class="kick" data-el="kicker">{escape(spec['kicker'])}</div>
<h1 data-el="title">{escape(spec['title'])}</h1>
<div class="sub" data-el="subtitle">{escape(spec['subtitle'])}</div>{legend}
<div class="plot">{''.join(rows)}</div>{notes}
<footer>{foot}</footer></div></body></html>"""


LAYOUT = """() => {
  const bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  const boxes = [];
  for (const e of els) {
    for (const r of e.getClientRects()) {
      if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside canvas: ' + e.dataset.el);
      boxes.push([e.dataset.el, r]);
    }
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') bad.push('clipped across: ' + e.dataset.el);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, r] = boxes[i], [b, s] = boxes[j];
    if (a === b) continue;
    const ox = Math.min(r.right, s.right) - Math.max(r.left, s.left), oy = Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top);
    if (ox > 1 && oy > 1) bad.push('overlap: ' + a + ' / ' + b);
  }
  for (const v of document.querySelectorAll('.val')) {
    const bar = v.previousElementSibling.getBoundingClientRect(), r = v.getBoundingClientRect();
    if (r.left < bar.right - 1) bad.push('value label over its bar: ' + v.dataset.el);
  }
  return bad;
}"""


def build(spec, here, sources, page_only=False):
    """sources: element name -> source cell (table, row key, column) for elements.tsv."""
    here = Path(here)
    doc = html_doc(spec)
    if page_only:
        here.mkdir(parents=True, exist_ok=True)
        (here / 'figure.html').write_text(doc, encoding='utf-8')
        print('page written: figure.html (no browser)')
        return
    from PIL import Image
    from playwright.sync_api import sync_playwright
    (here / 'scratch').mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=here / 'scratch', prefix='render-', ignore_cleanup_errors=True) as tmp:
        os.environ['TMPDIR'] = os.environ.get('POSTED_TMPDIR') or tmp
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
            page = browser.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
            page.set_content(doc)
            ok = page.evaluate("""async () => { await Promise.all([document.fonts.load('700 40px "Noto Serif"'), document.fonts.load('400 24px "Inter"'),
                 document.fonts.load('600 24px "Inter"'), document.fonts.load('700 24px "Inter"')]); await document.fonts.ready;
                 return document.fonts.check('700 40px "Noto Serif"') && document.fonts.check('600 24px "Inter"'); }""")
            if not ok:
                raise SystemExit('FAIL: embedded fonts not applied')
            errors = page.evaluate(LAYOUT)
            els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent])")
            png = page.screenshot(animations='disabled')
            browser.close()
    if errors:
        raise SystemExit('FAIL: layout: ' + '; '.join(errors))
    with Image.open(BytesIO(png)) as full:
        if full.size != (3000, 3000):
            raise SystemExit(f'FAIL: size {full.size}')
        for w in (1200, 560):
            full.resize((w, w), Image.Resampling.LANCZOS).save(here / f'figure_{w}.png')
    (here / 'figure.png').write_bytes(png)
    (here / 'figure.html').write_text(doc, encoding='utf-8')
    with open(here / 'elements.tsv', 'w', encoding='utf-8') as f:
        f.write('element\tkind\ttext\tsource_cell\n')
        for name, text in els:
            kind = 'title' if name == 'title' else 'subtitle' if name == 'subtitle' else 'kicker' if name == 'kicker' else \
                'bar label' if name.endswith('_label') else 'bar value' if name.endswith('_value') else 'bar note' if name.endswith('_note') else \
                'legend' if name.startswith('legend') else 'note' if name.startswith('note') else 'foot'
            f.write('\t'.join([name, kind, ' '.join(text.split()), sources.get(name, 'wording (no figure)')]) + '\n')
    print(f'render ok: figure.png 3000 x 3000, figure_1200.png, figure_560.png; {len(els)} text elements, none overlapping, none outside; elements.tsv written')
