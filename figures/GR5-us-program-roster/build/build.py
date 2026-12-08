#!/usr/bin/env python3
"""Draws the figure from record.tsv: every text element is a row of record.tsv, drawn character for character, with data-el = its id.
Run from the repository root:
  python3 -I -B figures/GR5-us-program-roster/build/build.py --out <folder> --page-only
      writes <folder>/figure.html (the page, the repository's fonts embedded); standard library only
  "${PYTHON:-python3}" -I -B figures/GR5-us-program-roster/build/build.py --out <folder>
      also renders the page with Playwright for Python and writes figure.png (2625 x 3000), figure_1200.png, figure_560.png and
      elements.tsv (every text element as the browser drew it); needs Playwright for Python and Pillow. The browser is the one the
      variable POSTED_CHROMIUM names, or Playwright's own Chromium when it is unset.
  "${PYTHON:-python3}" -I -B figures/GR5-us-program-roster/build/build.py --compare <picture> <other picture>
      prints how far two pictures of the same size differ; needs Pillow.
--record names another record.tsv (default: the one beside this folder). <folder> must be new or empty; nothing is removed.
The rendered page fails on page overflow, a text outside the margins, two texts that overlap, a clipped text, an amount over its bar,
or fonts that did not load. Bar lengths are computed here from the amounts as record.tsv prints them, on one scale: the largest
amount is 395 CSS pixels; a bar is never shorter than 1.5 CSS pixels."""
import argparse
import csv
import os
import sys
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FIG = HERE.parent
ROOT = FIG.parent.parent
FONTS = ROOT / 'fonts'
PAPER, INK, INK2, MUTED, RULE, KICK = '#FAF9F5', '#141413', '#4A4843', '#656157', '#E1DCD0', '#9A3E20'
CLASS_COLORS = {'News outlet': '#C96442', 'Journalism organisation': '#3A6EA5', 'Other media producer': '#B8962E'}
SHAPE = {'News outlet': 'circle', 'Journalism organisation': 'square', 'Other media producer': 'diamond'}
VW, VH, DPR = 1050, 1200, 2.5
BARX, BARMAX, BARMIN = 468, 395, 1.5


def load_record(path):
    with open(path, newline='', encoding='utf-8') as fh:
        rows = list(csv.reader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    return {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}


def font_css():
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


BASE = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{VW}px;height:{VH}px;background:{PAPER};color:{INK};font-family:'Inter'}}
.wrap{{width:{VW}px;height:{VH}px;padding:30px 40px 18px;display:flex;flex-direction:column}}
.kick{{font-size:12px;font-weight:600;letter-spacing:1.4px;color:{KICK};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;line-height:1.13;letter-spacing:-0.4px;margin-top:8px}}
.sub{{font-size:12.5px;line-height:1.36;color:{INK2};margin-top:9px}}
.pnote{{font-size:11.5px;line-height:1.36;color:{INK2};margin-top:6px}}
footer{{margin-top:10px;padding-top:8px;border-top:1.5px solid {RULE};font-size:10px;line-height:1.38;color:{MUTED}}}
footer div:first-child{{color:{INK};font-weight:600}}
.abs{{position:absolute;white-space:nowrap}}
"""


def page(R):
    def el(rid, tag='div', cls='', style=''):
        return f'<{tag} class="{cls}" data-el="{rid}" style="{style}">{escape(R[rid]["text"])}</{tag}>'

    def dollars(rid):
        return int(R[rid]['text'].replace('$', '').replace(',', ''))

    def marker(c, size):
        r = {'circle': '50%', 'square': '1.5px', 'diamond': '1.5px'}[SHAPE[c]]
        rot = 'transform:rotate(45deg) scale(.8);' if SHAPE[c] == 'diamond' else ''
        return f'<span class="mk" style="width:{size}px;height:{size}px;background:{CLASS_COLORS[c]};border-radius:{r};{rot}"></span>'

    n = sum(1 for k in R if k.startswith('U.') and k.endswith('.name'))
    vals = [dollars(f'U.{i}.usd') for i in range(n)]
    vmax = max(vals)
    rows = []
    for i in range(n):
        c = R[f'U.{i}.name']['class']
        w = BARMAX * vals[i] / vmax
        rows.append(f'<div class="rr">{el(f"U.{i}.place", "span", "pl")}{marker(c, 9)}{el(f"U.{i}.name", "span", "nm")}'
                    f'{el(f"U.{i}.grants", "span", "ng")}<span class="bar" style="width:{max(w, BARMIN):.2f}px;background:{CLASS_COLORS[c]}"></span>'
                    f'{el(f"U.{i}.usd", "span", "am")}</div>')
    legend = (f'<div class="legend">{el("U.legendhead", "span", "lh")}' +
              ''.join(f'<span class="li">{marker(c, 11)}{el(f"U.legend{j}", "span")}</span>' for j, c in enumerate(CLASS_COLORS)) + '</div>')
    style = BASE + f"""
h1{{font-size:31px}}
.legend{{display:flex;gap:20px;align-items:center;margin-top:10px;font-size:12px;font-weight:600;color:{INK}}}
.lh{{color:{INK2};font-weight:600}}
.li{{display:flex;align-items:center}}
.mk{{display:inline-block;flex:none;margin-right:7px}}
.list{{flex:1;display:flex;flex-direction:column;justify-content:space-between;margin-top:12px;min-height:0;border-top:1.5px solid {INK};padding-top:5px;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid {RULE}}}
.rr{{display:flex;align-items:center;font-size:12px;line-height:14px;height:14.6px}}
.pl{{width:22px;text-align:right;margin-right:9px;color:{MUTED};font-variant-numeric:tabular-nums;font-size:11px}}
.nm{{width:{BARX - 22 - 9 - 16 - 64}px;font-weight:600;color:{INK};white-space:nowrap;overflow:hidden}}
.ng{{width:64px;text-align:right;margin-right:12px;color:{MUTED};font-size:11px;white-space:nowrap}}
.bar{{height:9px;border-radius:0 2.5px 2.5px 0;flex:none}}
.am{{margin-left:7px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}}
"""
    body = (f'<div class="wrap">{el("U.kicker", cls="kick")}{el("U.title", "h1")}{el("U.subtitle", cls="sub")}{legend}'
            f'<div class="list">{"".join(rows)}</div>{el("U.note0", cls="pnote")}{el("U.note1", cls="pnote")}'
            f'<footer>{el("U.foot0")}{el("U.foot1")}</footer></div>')
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body>{body}</body></html>'


LAYOUT = """() => {
  const bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const W = window.innerWidth, H = window.innerHeight;
  const boxes = [];
  for (const e of document.querySelectorAll('[data-el]')) {
    for (const r of e.getClientRects()) {
      if (r.right > W - 30 || r.bottom > H - 10 || r.left < 30 || r.top < 20) bad.push('outside the margins: ' + e.dataset.el);
      boxes.push([e.dataset.el, r]);
    }
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') bad.push('clipped: ' + e.dataset.el);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, r] = boxes[i], [b, s] = boxes[j];
    if (a === b) continue;
    const ox = Math.min(r.right, s.right) - Math.max(r.left, s.left), oy = Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top);
    if (ox > 0.5 && oy > 0.5) bad.push('overlap: ' + a + ' / ' + b);
  }
  for (const e of document.querySelectorAll('.am')) {
    const b = e.previousElementSibling; if (b && b.classList.contains('bar') && e.getBoundingClientRect().left < b.getBoundingClientRect().right) bad.push('amount over its bar: ' + e.dataset.el);
  }
  return bad;
}"""


def render(doc, out, R):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    exe = os.environ.get('POSTED_CHROMIUM') or None
    with TemporaryDirectory(prefix='gr5-') as tmp:
        os.environ['TMPDIR'] = tmp
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=exe)
            version = browser.version
            pg = browser.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=DPR, offline=True)
            pg.set_content(doc)
            ok = pg.evaluate("""async () => { await Promise.all([document.fonts.load('700 30px "Noto Serif"'), document.fonts.load('400 12px "Inter"'),
                 document.fonts.load('600 12px "Inter"'), document.fonts.load('700 12px "Inter"')]); await document.fonts.ready;
                 return document.fonts.check('700 30px "Noto Serif"') && document.fonts.check('600 12px "Inter"'); }""")
            if not ok:
                raise SystemExit('FAIL: embedded fonts not applied')
            errors = pg.evaluate(LAYOUT)
            els = pg.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent])")
            png = pg.screenshot(animations='disabled')
            browser.close()
    if errors:
        raise SystemExit('FAIL: layout: ' + '; '.join(errors[:15]))
    with Image.open(BytesIO(png)) as full:
        if full.size != (round(VW * DPR), round(VH * DPR)):
            raise SystemExit(f'FAIL: size {full.size}')
        for w in (1200, 560):
            full.resize((w, round(w * full.size[1] / full.size[0])), Image.Resampling.LANCZOS).save(out / f'figure_{w}.png')
    (out / 'figure.png').write_bytes(png)
    with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as fh:
        fh.write('element_id\tkind\ttext_as_drawn\n')
        for rid, text in els:
            fh.write('\t'.join([rid, R[rid]['kind'], text]) + '\n')
    print(f'browser: {version}')
    print(f'rendered: figure.png {round(VW * DPR)} x {round(VH * DPR)}; {len(els)} text elements, none overlapping, none outside the margins, '
          f'none clipped; elements.tsv written')


def compare(a, b):
    from PIL import Image, ImageChops
    with Image.open(a) as x, Image.open(b) as y:
        x, y = x.convert('RGB'), y.convert('RGB')
        if x.size != y.size:
            raise SystemExit(f'FAIL: sizes differ: {x.size} and {y.size}')
        same = Path(a).read_bytes() == Path(b).read_bytes()
        h = ImageChops.difference(x, y).histogram()
        mean = sum(sum(i * c for i, c in enumerate(h[k * 256:(k + 1) * 256])) for k in range(3)) / (3 * x.size[0] * x.size[1])
        gx = list(x.convert('L').resize((64, 64), Image.Resampling.BOX).tobytes())
        gy = list(y.convert('L').resize((64, 64), Image.Resampling.BOX).tobytes())
    mx, my = sum(gx) / len(gx), sum(gy) / len(gy)
    cov = sum((p - mx) * (q - my) for p, q in zip(gx, gy))
    vx, vy = sum((p - mx) ** 2 for p in gx), sum((q - my) ** 2 for q in gy)
    corr = cov / (vx * vy) ** 0.5 if vx and vy else (1.0 if gx == gy else 0.0)
    print(f'byte-identical: {"yes" if same else "no"}; mean difference per channel {mean:.3f} of 255; grey correlation at 64 x 64 {corr:.5f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', help='a new or empty folder')
    ap.add_argument('--page-only', action='store_true', help='write the page only, without a browser')
    ap.add_argument('--record', default=str(FIG / 'record.tsv'))
    ap.add_argument('--compare', nargs=2, metavar='PICTURE')
    a = ap.parse_args()
    if a.compare:
        compare(*a.compare)
        return
    if not a.out:
        raise SystemExit('give --out <folder> (or --compare <picture> <other picture>)')
    out = Path(a.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f'{out} is not empty; give a new folder')
    out.mkdir(parents=True, exist_ok=True)
    R = load_record(a.record)
    doc = page(R)
    (out / 'figure.html').write_text(doc, encoding='utf-8')
    if a.page_only:
        print(f'page written: {out.name}/figure.html')
        return
    render(doc, out, R)


if __name__ == '__main__':
    main()
