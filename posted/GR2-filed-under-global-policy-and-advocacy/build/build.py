"""Draw the two figures from record.tsv only (every text element is a record row, drawn character for character).

Run from the repository root:
  python3 -I -B posted/GR2-filed-under-global-policy-and-advocacy/build/build.py --out <folder> [--page-only]

Writes out/<name>/figure.png (2625 x 3000), figure_1200.png, figure_560.png, figure.html and elements.tsv (element, kind, text, record id,
source). Fails on page overflow, on text outside the canvas, on two text elements that overlap, or on a clipped name. House manner copied
from the overview figures' library (fonts from the repository's fonts/ folder, warm paper, terracotta accent; the class
colors there were validated with the dataviz validator on this paper). Geometry (block heights, ribbons, bars) is computed here from the
dollars in record.tsv; nothing else is typed onto the picture.

Changed for the public repository (each change listed in REPRODUCE.md): this copy builds the figure 'division' only (posted as GR2); the
record is read from input/record_as_drawn.tsv (the original record, rows of this figure, columns id, figure, text and kind, without the notes in brackets of the kind column); FONTS is
the repository's fonts/ folder; output folder and --page-only (write the page, no browser); the elements table gives the record's kind
in place of its original source; the browser is Playwright's own Chromium unless POSTED_CHROMIUM names an executable; TMPDIR is left to the
caller when POSTED_TMPDIR is set."""
import csv, os, sys
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / 'fonts'
OUT = None   # the output folder, set from --out
PAPER, INK, INK2, MUTED, RULE, KICK = '#FAF9F5', '#141413', '#4A4843', '#656157', '#E1DCD0', '#9A3E20'
HUE, HUE_DARK, FLOW, GRAY = '#C96442', '#A8492B', '#EBC0AE', '#BDB7AA'
CLASS_COLORS = {'News outlet': '#C96442', 'Journalism organisation': '#3A6EA5', 'Other media producer': '#B8962E'}
SHAPE = {'News outlet': 'circle', 'Journalism organisation': 'square', 'Other media producer': 'diamond'}
VW, DPR = 1050, 2.5
VH_BY = {'division': 1256, 'us_program': 1200}   # CSS px; the division figure is taller for the line under its title


def load_record():
    with open(HERE.parent / 'input' / 'record_as_drawn.tsv', newline='', encoding='utf-8') as fh:
        rows = list(csv.reader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = rows[0]
    return {r[0]: dict(zip(head, r)) for r in rows[1:]}


R = load_record()


def T(rid):
    return R[rid]['text']


def el(rid, tag='div', cls='', style=''):
    return f'<{tag} class="{cls}" data-el="{rid}" style="{style}">{escape(T(rid))}</{tag}>'


def dollars(rid):
    return int(T(rid).replace('$', '').replace(',', ''))


def font_css():
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


def base(VH):
    return f"""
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


# ---------------------------------------------------------------------------------------------------------------------------------
# Figure 1: the divisions, the one in the accent color fanning out to its organisations
# ---------------------------------------------------------------------------------------------------------------------------------
def ribbon(x0, a0, b0, x1, a1, b1, fill, extra=''):
    m = (x0 + x1) / 2
    return (f'<path d="M{x0:.2f},{a0:.2f} C{m:.2f},{a0:.2f} {m:.2f},{a1:.2f} {x1:.2f},{a1:.2f} L{x1:.2f},{b1:.2f} '
            f'C{m:.2f},{b1:.2f} {m:.2f},{b0:.2f} {x0:.2f},{b0:.2f} Z" fill="{fill}" {extra}/>')


def division_html():
    H, W = 846, VW - 80                         # drawing box (CSS px)
    LABW, BX, BW, NX, NW, EX, NAMEX = 214, 222, 34, 382, 12, 528, 541
    P, HEAD, SECGAP = 14.0, 33, 14
    divs = sorted({k.split('.')[1] for k in R if k.startswith('D.div') and k.endswith('.name')}, key=lambda s: int(s[3:]))
    vals = [dollars(f'D.{d}.usd') for d in divs]
    mins = [100] + [26] * (len(divs) - 1)        # room each label needs (CSS px)
    g = 5
    lo, hi = 0.0, 10.0
    for _ in range(60):                         # the largest scale (px per $1M) at which the column fits the box
        k = (lo + hi) / 2
        need = sum(max(v / 1e6 * k, mn) for v, mn in zip(vals, mins)) + g * (len(divs) - 1)
        lo, hi = (k, hi) if need <= H else (lo, k)
    k = lo
    svg, html = [], []
    y = 0.0
    blocks = []
    for i, (d, v, mn) in enumerate(zip(divs, vals, mins)):
        h = v / 1e6 * k
        row = max(h, mn)
        blocks.append((y, h))
        color = HUE if i == 0 else GRAY
        svg.append(f'<rect x="{BX}" y="{y:.2f}" width="{BW}" height="{max(h, 0.8):.2f}" fill="{color}" rx="1.5"/>')
        if i == 0:
            top = y + h / 2 - 52
            html.append(f'<div class="abs" style="left:0;top:{top:.1f}px;width:{LABW}px;text-align:right;white-space:normal">'
                        f'{el(f"D.{d}.name", cls="dl0")}{el(f"D.{d}.usd", cls="dv0")}{el(f"D.{d}.share", cls="ds0")}</div>')
        else:
            html.append(f'<div class="abs" style="left:0;top:{y - 1.5:.1f}px;width:{LABW}px;text-align:right">'
                        f'{el(f"D.{d}.name", cls="dl")}{el(f"D.{d}.usd", cls="dv")}</div>')
        y += row + g
    gy, gh = blocks[0]
    # the list column: two sections
    sections = []
    yy = 0.0
    for tag in ('n', 'j'):
        n = sum(1 for kk in R if kk.startswith(f'D.{tag}.') and kk.endswith('.name') and kk.split('.')[2].isdigit())
        top = yy
        rows_y = [top + HEAD + i * P for i in range(n + 1)]       # n named rows, then the "more" line
        sections.append((tag, top, n, rows_y))
        yy = rows_y[-1] + P + SECGAP
    assert yy - SECGAP <= H + 0.5, f'list too tall: {yy - SECGAP:.1f} > {H}'
    # class nodes: same scale, centered on their rows
    cls_vals = {}
    for tag, top, n, rows_y in sections:
        names = [f'D.{tag}.{i}' for i in range(n)]
        vs = [dollars(f'{x}.usd') for x in names]
        more = T(f'D.{tag}.more')
        rest = int(more.split(': $')[1].split(' ')[0].replace(',', ''))
        cls_vals[tag] = (vs, rest)
    tot = {t: sum(v) + r for t, (v, r) in cls_vals.items()}
    # GPA block split into the two class ribbons
    a = gy
    node_pos = {}
    for tag, top, n, rows_y in sections:
        hh = tot[tag] / 1e6 * k
        mid = (rows_y[0] + rows_y[-1] + P) / 2
        ny = mid - hh / 2
        node_pos[tag] = (ny, hh)
        svg.append(ribbon(BX + BW, a, a + hh, NX, ny, ny + hh, FLOW, f'stroke="{PAPER}" stroke-width="1"'))
        svg.append(f'<rect x="{NX}" y="{ny:.2f}" width="{NW}" height="{hh:.2f}" fill="{HUE_DARK}" rx="1.5"/>')
        a += hh
    # fan from each node to its rows
    for tag, top, n, rows_y in sections:
        ny, hh = node_pos[tag]
        vs, rest = cls_vals[tag]
        s = ny
        for i, v in enumerate(vs + [rest]):
            th = v / 1e6 * k
            cy = rows_y[i] + P / 2
            end = min(th, P - 4)
            last = i == len(vs)
            fill = 'url(#hatch)' if last else FLOW
            svg.append(ribbon(NX + NW, s, s + th, EX, cy - end / 2, cy + end / 2, fill, f'stroke="{PAPER}" stroke-width="0.7"'))
            svg.append(f'<rect x="{EX}" y="{cy - max(end, 2) / 2:.2f}" width="6" height="{max(end, 2):.2f}" fill="{HUE_DARK if not last else HUE}" opacity="{1 if not last else 0.55}"/>')
            s += th
        html.append(f'<div class="abs" style="left:{NAMEX}px;top:{top:.1f}px;width:{W - NAMEX}px">'
                    f'{el(f"D.{tag}.head", cls="ch")}{el(f"D.{tag}.stat", cls="cs")}</div>')
        for i in range(n):
            html.append(f'<div class="abs row" style="left:{NAMEX}px;top:{rows_y[i]:.1f}px;width:{W - NAMEX}px;height:{P}px">'
                        f'{el(f"D.{tag}.{i}.name", "span", "nm")}{el(f"D.{tag}.{i}.usd", "span", "am")}</div>')
        html.append(f'<div class="abs row" style="left:{NAMEX}px;top:{rows_y[n]:.1f}px;width:{W - NAMEX}px;height:{P}px">{el(f"D.{tag}.more", "span", "more")}</div>')
    defs = (f'<defs><pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="5" height="5" fill="{FLOW}" opacity="0.55"/><line x1="0" y1="0" x2="0" y2="5" stroke="{HUE}" stroke-width="1.6"/></pattern></defs>')
    style = base(VH_BY['division']) + f"""
h1{{font-size:30px}}
.base{{font-size:18px;font-weight:600;line-height:1.3;color:{KICK};margin-top:8px}}
.draw{{position:relative;height:{H}px;margin-top:16px;flex:none}}
.draw svg{{position:absolute;left:0;top:0}}
.dl0{{font-size:14.5px;font-weight:700;line-height:1.2;color:{INK}}}
.dv0{{font-size:25px;font-weight:700;line-height:1.15;margin-top:4px;color:{INK}}}
.ds0{{font-size:12.5px;font-weight:600;color:{HUE_DARK};margin-top:2px}}
.dl{{font-size:11px;font-weight:600;line-height:1.2;color:{INK2}}}
.dv{{font-size:11px;line-height:1.2;color:{MUTED}}}
.ch{{font-size:12px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;color:{HUE_DARK};line-height:1.25}}
.cs{{font-size:11px;color:{INK2};line-height:1.3}}
.row{{display:flex;align-items:center;justify-content:space-between;font-size:11.6px;line-height:{P}px}}
.nm{{font-weight:600;color:{INK}}}
.am{{font-weight:700;font-variant-numeric:tabular-nums;color:{INK}}}
.more{{font-weight:600;color:{INK2};font-style:italic}}
"""
    body = (f'<div class="wrap">{el("D.kicker", cls="kick")}{el("D.title", "h1")}{el("D.baseline", cls="base")}{el("D.subtitle", cls="sub")}'
            f'<div class="draw"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{"".join(svg)}</svg>{"".join(html)}</div>'
            f'<div style="flex:1"></div>{el("D.note0", cls="pnote")}{el("D.note1", cls="pnote")}'
            f'<footer>{el("D.foot0")}{el("D.foot1")}</footer></div>')
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body>{body}</body></html>', f'scale {k:.4f} px per $1M (CSS)'


# ---------------------------------------------------------------------------------------------------------------------------------
# Figure 2: the "U.S. Program" roster, 53 rows, largest first
# ---------------------------------------------------------------------------------------------------------------------------------
def marker(cls, size):
    c, s = CLASS_COLORS[cls], SHAPE[cls]
    r = {'circle': '50%', 'square': '1.5px', 'diamond': '1.5px'}[s]
    rot = 'transform:rotate(45deg) scale(.8);' if s == 'diamond' else ''
    return f'<span class="mk" style="width:{size}px;height:{size}px;background:{c};border-radius:{r};{rot}"></span>'


def class_of(i):
    src = R[f'U.{i}.name']['source_words'].split(' ')
    for c in CLASS_COLORS:
        if f' {c} ' in ' ' + R[f'U.{i}.name']['source_words'] + ' ':
            return c
    raise SystemExit(f'no class for U.{i}')


def us_program_html():
    n = sum(1 for kk in R if kk.startswith('U.') and kk.endswith('.name'))
    vals = [dollars(f'U.{i}.usd') for i in range(n)]
    vmax = max(vals)
    BARX, BARMAX = 468, 395
    rows = []
    for i in range(n):
        c = class_of(i)
        w = BARMAX * vals[i] / vmax
        rows.append(f'<div class="rr">{el(f"U.{i}.place", "span", "pl")}{marker(c, 9)}{el(f"U.{i}.name", "span", "nm")}'
                    f'{el(f"U.{i}.grants", "span", "ng")}<span class="bar" style="width:{max(w, 1.5):.2f}px;background:{CLASS_COLORS[c]}"></span>'
                    f'{el(f"U.{i}.usd", "span", "am")}</div>')
    legend = (f'<div class="legend">{el("U.legendhead", "span", "lh")}' +
              ''.join(f'<span class="li">{marker(c, 11)}{el(f"U.legend{j}", "span")}</span>' for j, c in enumerate(CLASS_COLORS)) + '</div>')
    style = base(VH_BY['us_program']) + f"""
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
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body>{body}</body></html>', f'bar scale {BARMAX}px = {vmax}'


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
  const base = document.querySelector('.base'), sub = document.querySelector('.sub'), h1 = document.querySelector('h1');
  if (base) {   // figure 1 v2: the baseline line sits between the title and the subtitle, in type clearly larger than the subtitle
    const fb = parseFloat(getComputedStyle(base).fontSize), fs = parseFloat(getComputedStyle(sub).fontSize);
    if (!(fb >= fs * 1.3)) bad.push('baseline line not clearly larger than the subtitle');
    if (!(base.getBoundingClientRect().top >= h1.getBoundingClientRect().bottom && base.getBoundingClientRect().bottom <= sub.getBoundingClientRect().top)) bad.push('baseline line not between title and subtitle');
  }
  const draw = document.querySelector('.draw');
  if (draw) {   // figure 1: names must clear the ribbons' end caps (x of names > 528 + 6 within the drawing)
    const d = draw.getBoundingClientRect();
    for (const e of document.querySelectorAll('.nm, .more, .ch, .cs')) if (e.getBoundingClientRect().left - d.left < 536) bad.push('text over a ribbon: ' + e.dataset.el);
    for (const e of document.querySelectorAll('.dl, .dl0, .dv, .dv0, .ds0')) if (e.getBoundingClientRect().right - d.left > 220) bad.push('label over a block: ' + e.dataset.el);
  }
  for (const e of document.querySelectorAll('.am')) {   // figure 2: value right of its bar
    const b = e.previousElementSibling; if (b && b.classList.contains('bar') && e.getBoundingClientRect().left < b.getBoundingClientRect().right) bad.push('value over bar: ' + e.dataset.el);
  }
  return bad;
}"""


def render(name):
    VH = VH_BY[name]
    doc, info = {'division': division_html, 'us_program': us_program_html}[name]()
    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    if '--page-only' in sys.argv:
        (out / 'figure.html').write_text(doc, encoding='utf-8')
        print('page written: figure.html (no browser)')
        return
    from PIL import Image
    from playwright.sync_api import sync_playwright
    (out / 'scratch').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=out / 'scratch', prefix='render-', ignore_cleanup_errors=True) as tmp:
        os.environ['TMPDIR'] = os.environ.get('POSTED_TMPDIR') or tmp
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
            page = browser.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=DPR, offline=True)
            page.set_content(doc)
            ok = page.evaluate("""async () => { await Promise.all([document.fonts.load('700 30px "Noto Serif"'), document.fonts.load('400 12px "Inter"'),
                 document.fonts.load('600 12px "Inter"'), document.fonts.load('700 12px "Inter"')]); await document.fonts.ready;
                 return document.fonts.check('700 30px "Noto Serif"') && document.fonts.check('600 12px "Inter"'); }""")
            if not ok:
                raise SystemExit('FAIL: embedded fonts not applied')
            errors = page.evaluate(LAYOUT)
            els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent])")
            png = page.screenshot(animations='disabled')
            browser.close()
    if errors:
        raise SystemExit('FAIL: layout: ' + '; '.join(errors[:15]))
    with Image.open(BytesIO(png)) as full:
        if full.size != (round(VW * DPR), round(VH * DPR)):
            raise SystemExit(f'FAIL: size {full.size}')
        for w in (1200, 560):
            full.resize((w, round(w * full.size[1] / full.size[0])), Image.Resampling.LANCZOS).save(out / f'figure_{w}.png')
    (out / 'figure.png').write_bytes(png)
    (out / 'figure.html').write_text(doc, encoding='utf-8')
    with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
        f.write('element\tkind\ttext\trecord_id\tsource\n')
        for rid, text in els:
            f.write('\t'.join([rid, R[rid]['kind'], text, rid, 'input/record_as_drawn.tsv']) + '\n')
    print(f'render ok: out/{name}/figure.png {round(VW * DPR)} x {round(VH * DPR)}, figure_1200.png, figure_560.png; {len(els)} text elements, '
          f'none overlapping, none outside the margins, none clipped; {info}; elements.tsv written')


if __name__ == '__main__':
    if '--out' not in sys.argv:
        raise SystemExit('usage: build.py --out <folder> [--page-only]')
    OUT = Path(sys.argv[sys.argv.index('--out') + 1])
    render('division')
