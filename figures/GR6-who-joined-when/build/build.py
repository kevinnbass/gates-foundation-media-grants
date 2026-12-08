#!/usr/bin/env python3
"""Builds the figure from record.tsv (every text, number and name; each text element is drawn with data-el = its record id); it reads
no table. Nothing printed is typed here.
Run from the repository root:
  python3 -I -B figures/<folder>/build/build.py joined --out <folder> --page-only     # the page (HTML, fonts embedded) and elements.tsv
  python3 -I -B figures/<folder>/build/build.py joined --out <folder>                 # also the picture, with Playwright's Chromium
The page is 875 x 1000 CSS pixels; the picture is rendered at 3x (2625 x 3000). The render fails on overflow, on text outside the canvas,
or on two text elements that overlap. The browser is Playwright's own Chromium unless the
environment variable POSTED_CHROMIUM names an executable. Writes into <folder>; the render also uses a temporary folder
of its own, which it removes when the browser closes. It draws GR6."""
import argparse, csv, json, os, re
from base64 import b64encode
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = FOLDER.parent.parent

FONTS = ROOT / 'fonts'     # the repository's font files (Noto Serif Bold, Inter), the same files the figure was drawn with
PAPER, INK, INK2, MUTED, RULE, HAIR = '#FAF9F5', '#141413', '#3D3A35', '#656157', '#E1DCD0', '#EAE5DA'
ACCENT, ACCENT_INK, GRAY, TINT = '#C8321F', '#9A3E20', '#B3AC9E', '#F6DED6'
SHAPE = {'News outlet': 'circle', 'Journalism organisation': 'square', 'Other media producer': 'diamond'}
VW, VH, DPR = 875, 1000, 3


def record():
    with open(FOLDER / 'record.tsv', encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    return {r['id']: r for r in rows}


REC = record()


def T(i):
    """The text of record row i, escaped, wrapped with its data-el."""
    return escape(REC[i]['text'])


def el(i, cls='', tag='span', style='', attrs=''):
    return f'<{tag} class="{cls}" data-el="{i}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}{(" " + attrs) if attrs else ""}>{T(i)}</{tag}>'


def fields(i):
    return dict(json.loads(REC[i]['fields']))


def shape(cls, size, color=MUTED):
    s = SHAPE[cls]
    r = {'circle': '50%', 'square': '1.5px', 'diamond': '1px'}[s]
    rot = 'transform:rotate(45deg) scale(.80);' if s == 'diamond' else ''
    return f'<span class="mk mk-{s}" style="width:{size}px;height:{size}px;background:{color};border-radius:{r};{rot}"></span>'


def font_css():
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


BASE_CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{VW}px;height:{VH}px;background:{PAPER};color:{INK};font-family:'Inter';-webkit-font-smoothing:antialiased}}
.wrap{{width:{VW}px;height:{VH}px;padding:22px 28px 14px;display:flex;flex-direction:column;overflow:hidden}}
.kick{{font-size:9px;font-weight:600;letter-spacing:1.1px;color:{ACCENT_INK};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;font-size:24.5px;line-height:1.14;letter-spacing:-0.3px;margin-top:6px;color:{INK}}}
.sub{{font-size:10.6px;line-height:1.34;color:{INK2};margin-top:6px}}
.legend{{display:flex;flex-wrap:wrap;align-items:center;column-gap:11px;row-gap:3px;margin-top:8px;font-size:8.9px;font-weight:600;color:{INK}}}
.li{{display:inline-flex;align-items:center;gap:5px}} .li.muted{{font-weight:400;color:{MUTED}}}
.sw{{display:inline-block;width:20px;height:5px;border-radius:1px}}
.mk{{display:inline-block;flex:none}}
.notes{{margin-top:5px;font-size:8.1px;line-height:1.32;color:{INK2}}}
footer{{margin-top:6px;padding-top:4px;border-top:1px solid {RULE};font-size:7.3px;line-height:1.32;color:{MUTED}}}
footer div:first-child{{color:{INK};font-weight:600}}
"""

LAYOUT_JS = """(dims) => {
  const [W, H] = dims, bad = [], info = {};
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 0.5 || wrap.scrollWidth > wrap.clientWidth + 0.5) bad.push('page overflows by ' + (wrap.scrollHeight - wrap.clientHeight) + ' px');
  const texts = [...document.querySelectorAll('[data-el]')].filter(e => !e.dataset.mark);
  const boxes = [];
  for (const e of texts) {
    const rs = [...e.getClientRects()];
    if (!rs.length && e.textContent.trim()) bad.push('not rendered: ' + e.dataset.el);
    for (const r of rs) {
      if (r.right > W + 0.5 || r.bottom > H + 0.5 || r.left < -0.5 || r.top < -0.5) bad.push('outside canvas: ' + e.dataset.el);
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
  for (const m of document.querySelectorAll('[data-measure]')) info[m.dataset.measure] = Math.round(m.getBoundingClientRect().height * 10) / 10;
  info.free = Math.round((wrap.clientHeight - wrap.scrollHeight) * 10) / 10;
  const last = wrap.lastElementChild.getBoundingClientRect(); info.bottom_of_foot = Math.round(last.bottom * 10) / 10;
  return [bad, info];
}"""


def render(doc, outdir):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    outdir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='render-', ignore_cleanup_errors=True) as tmp:
        os.environ['TMPDIR'] = tmp
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
            page = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=DPR, offline=True)
            page.set_content(doc)
            ok = page.evaluate("""async () => { for (const f of ['700 20px "Noto Serif"', '400 12px "Inter"', '500 12px "Inter"', '600 12px "Inter"', '700 12px "Inter"'])
                 await document.fonts.load(f); await document.fonts.ready;
                 return document.fonts.check('700 20px "Noto Serif"') && document.fonts.check('600 12px "Inter"') && document.fonts.check('400 12px "Inter"'); }""")
            if not ok:
                raise SystemExit('FAIL: embedded fonts not applied')
            bad, info = page.evaluate(LAYOUT_JS, [VW, VH])
            els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.dataset.mark ? (e.dataset.txt || '') : e.textContent])")
            png = page.screenshot(animations='disabled')
            b.close()
    print('measured:', json.dumps(info))
    if bad:
        raise SystemExit('FAIL: layout: ' + '; '.join(bad[:20]) + (f' (+{len(bad) - 20} more)' if len(bad) > 20 else ''))
    with Image.open(BytesIO(png)) as im:
        if im.size != (VW * DPR, VH * DPR):
            raise SystemExit(f'FAIL: size {im.size}')
    (outdir / 'figure.png').write_bytes(png)
    write_page(doc, outdir)
    if [n for n, _ in els] != [n for n, _ in page_elements(doc)] or [' '.join(t.split()) for _, t in els] != [' '.join(t.split()) for _, t in page_elements(doc)]:
        raise SystemExit('FAIL: the browser\'s element texts differ from the page\'s')
    print(f'render ok: {outdir.name}/figure.png {VW * DPR} x {VH * DPR}; {len(els)} elements; '
          'none overlapping, none outside')


class _Els(HTMLParser):
    """The text of every [data-el] element of the page, in document order, as the browser's textContent gives it (a mark: its data-txt)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'data-el' in a:
            self.out.append([a['data-el'], a.get('data-txt', '') if a.get('data-mark') else ''])
            self.stack.append((tag, len(self.out) - 1, bool(a.get('data-mark'))))
        else:
            self.stack.append((tag, None, False))

    def handle_endtag(self, tag):
        while self.stack:
            t, _, _ = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        for _, i, mark in self.stack:
            if i is not None and not mark:
                self.out[i][1] += data


def page_elements(doc):
    p = _Els()
    p.feed(doc[doc.index('<body>'):])
    return p.out


def write_page(doc, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / 'figure.html').write_text(doc, encoding='utf-8')
    with open(outdir / 'elements.tsv', 'w', encoding='utf-8', newline='') as fh:
        fh.write('element\tkind\ttext\trecord_id\tsource_cell\n')
        for name, text in page_elements(doc):
            r = REC[name]
            fh.write('\t'.join([name, r['kind'], ' '.join(text.split()), name, r['source']]) + '\n')
    print(f'page written: {outdir.name}/figure.html and elements.tsv')


# =============================================================== the figure: who first appears when
def joined_doc():
    v = {'name': 9.8, 'year': 11.5, 'count': 11.5, 'rowpad': 2.3, 'yw': 47, 'cw': 17, 'mk': 6.2, 'band': 11.0, 'band2': 9.2}
    years = sorted({k.split('_')[2] for k in REC if k.startswith('J_year_')})
    new_years = {'2025', '2026'}                        # the accent: a first grant dated 2025 or 2026 (record J_leg_red)
    assert fields('J_leg_red')['n_first_2025_26'] == sum(1 for k in REC if re.fullmatch(r'J_y(2025|2026)_\d+', k))
    heads = {'1997': 'J_br0', '2016': 'J_br1'}                   # the two columns: first grant 1997 to 2015, and 2016 or later
    bands = {'2020': 'J_br2', '2025': 'J_br3'}                   # dividers inside the second column
    cols = {'1997': [], '2016': []}
    rows = None
    for y in years:
        if y in heads:
            rows = cols[y]
            rows.append(f'<div class="chead">{el(heads[y], "chl")}</div>')
        if y in bands:
            b = bands[y]
            rows.append(f'<div class="band{" acc" if y in new_years else ""}"><span class="bline"></span>{el(b, "blab")}</div>')
        k, names = 0, []
        while f'J_y{y}_{k}' in REC:
            i = f'J_y{y}_{k}'
            cls = fields(i)[f'first_by_year/{y}/{k}'][1]
            new = y in new_years
            note = el(f'{i}_note', 'nnote') if f'{i}_note' in REC else ''
            names.append(f'<span class="nm{" new" if new else ""}">{shape(cls, v["mk"], ACCENT if new else MUTED)}'
                         f'{el(i, "nt", attrs=f"data-shape={chr(34)}{SHAPE[cls]}{chr(34)} data-new={chr(34)}{int(new)}{chr(34)}")}{note}</span>')
            k += 1
        yt = REC[f'J_year_{y}']['text']
        ylab = (f'<span class="yr" data-el="J_year_{y}">{escape(yt.split(" ", 1)[0])} <span class="ysm">{escape(yt.split(" ", 1)[1])}</span></span>'
                if ' ' in yt else el(f'J_year_{y}', 'yr'))
        rows.append(f'<div class="yrow{" acc" if y in new_years else ""}"><div class="yc">{ylab}</div><div class="cc">{el(f"J_count_{y}", "ct")}</div>'
                    f'<div class="names">{"".join(names)}</div></div>')
    css = BASE_CSS + f"""
.roster{{margin-top:10px;display:grid;grid-template-columns:1fr 1fr;column-gap:22px;align-items:start}} .rcol{{display:flex;flex-direction:column;min-width:0}}
.chead{{border-bottom:2px solid {INK};padding:0 0 3px 4px;margin-bottom:1px}} .chl{{font-size:{v['band']}px;font-weight:700;color:{INK}}}
.yrow{{display:flex;align-items:flex-start;border-top:1px solid {HAIR};padding:{v['rowpad']}px 0}}
.yrow.acc{{background:{TINT}}}
.yc{{width:{v['yw']}px;flex:none;padding-left:4px;font-size:{v['year']}px;line-height:1.15}} .cc{{width:{v['cw']}px;flex:none;text-align:right;padding-right:10px;box-sizing:content-box;font-size:{v['count']}px;line-height:1.15}}
.yr{{font-size:{v['year']}px;font-weight:700;line-height:1.15;color:{INK};font-variant-numeric:tabular-nums;display:block}}
.ysm{{display:block;font-size:7.2px;font-weight:600;color:{INK2};line-height:1.1;white-space:nowrap}}
.yrow.acc .yr{{color:{ACCENT_INK}}}
.ct{{font-size:{v['count']}px;font-weight:700;color:{INK2};line-height:1.15;font-variant-numeric:tabular-nums}}
.yrow.acc .ct{{color:{ACCENT_INK}}}
.names{{flex:1;min-width:0;display:flex;flex-wrap:wrap;column-gap:10px;row-gap:1px;padding-top:0.8px}}
.nm{{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;font-size:{v['name']}px;font-weight:600;line-height:1.25;color:{INK}}}
.nm.new{{color:#B3301C;font-weight:700}}
.nnote{{font-weight:400;color:{MUTED};font-size:{v['name'] - 1.4}px;margin-left:2px}}
.band{{display:flex;align-items:center;gap:8px;margin:5px 0 2px;padding-left:4px}}
.band .bline{{flex:1;height:0;border-top:1.6px solid {INK}}} .band.acc .bline{{border-top-color:{ACCENT}}}
.blab{{font-size:{v['band2']}px;font-weight:700;color:{INK};white-space:nowrap;order:-1}} .band.acc .blab{{color:{ACCENT_INK}}}
.legend .acsw{{display:inline-block;width:14px;height:9px;border-radius:2px;background:{TINT};border:1.5px solid {ACCENT}}}
"""
    leg = ('<div class="legend">' + ''.join(f'<span class="li">{shape(c, 6.4)}{el(f"J_leg_{k}")}</span>'
                                            for k, c in (('news', 'News outlet'), ('jo', 'Journalism organisation'), ('omp', 'Other media producer')))
           + f'<span class="li muted">{el("J_leg_cls")}</span><span class="li"><span class="acsw"></span>{el("J_leg_red")}</span></div>')
    body = f"""<div class="wrap">
{el('J_kicker', 'kick', 'div')}
{el('J_title', '', 'h1')}
{el('J_subtitle', 'sub', 'div')}
{leg}
<div class="roster" data-measure="roster"><div class="rcol">{''.join(cols['1997'])}</div><div class="rcol">{''.join(cols['2016'])}</div></div>
<div class="notes" data-measure="notes">{el('J_note0')} {el('J_note1')} {el('J_note2')}</div>
<footer data-measure="foot">{el('J_foot0', '', 'div')}{el('J_foot1', '', 'div')}</footer>
</div>"""
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{css}</style></head><body>{body}</body></html>'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=['joined'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--page-only', action='store_true')
    a = ap.parse_args()
    doc = joined_doc()
    if a.page_only:
        write_page(doc, Path(a.out))
    else:
        render(doc, Path(a.out))
