#!/usr/bin/env python3
"""Builds the figure from record.tsv (every text, number and name; each text element is drawn with data-el = its record id) and
input/tables/grant_spans.tsv (bar positions, checked against the record's bar rows before drawing). Nothing printed is typed here.
Run from the repository root:
  python3 -I -B figures/<folder>/build/build.py running --out <folder> --page-only     # the page (HTML, fonts embedded) and elements.tsv
  python3 -I -B figures/<folder>/build/build.py running --out <folder>                 # also the picture, with Playwright's own browser
The page is 875 x 1000 CSS pixels; the picture is rendered at 3x (2625 x 3000). The render fails on overflow, on text outside the canvas,
on two text elements that overlap, or on the end-of-2026 line crossing a text. The browser is Playwright's own browser (with Playwright 1.62.0,
Chrome Headless Shell 151.0.7922.34) unless the environment variable POSTED_CHROMIUM names an executable. Writes into <folder>; the render also uses a temporary folder
of its own, which it removes when the browser closes. It draws GR1 only."""
import argparse, csv, json, os, sys
from base64 import b64encode
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = FOLDER.parent.parent
sys.path.insert(0, str(HERE))
import figfacts as F  # noqa: E402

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
  for (const ln of document.querySelectorAll('.end-line')) {
    const L = ln.getBoundingClientRect();
    for (const [a, r] of boxes) {
      if (a === 'R_line_end2026') continue;
      const ox = Math.min(r.right, L.right) - Math.max(r.left, L.left), oy = Math.min(r.bottom, L.bottom) - Math.max(r.top, L.top);
      if (ox > 0 && oy > 0) bad.push('end-of-2026 line crosses text: ' + a);
    }
  }
  for (const m of document.querySelectorAll('[data-measure]')) info[m.dataset.measure] = Math.round(m.getBoundingClientRect().height * 10) / 10;
  info.free = Math.round((wrap.clientHeight - wrap.scrollHeight) * 10) / 10;
  const last = wrap.lastElementChild.getBoundingClientRect(); info.bottom_of_foot = Math.round(last.bottom * 10) / 10;
  return [bad, info];
}"""


def render(doc, outdir, kinds):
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
    print(f'render ok: {outdir.name}/figure.png {VW * DPR} x {VH * DPR}; {len(els)} elements '
          f'({sum(1 for n, _ in els if REC[n]["kind"] == "bar")} bars); none overlapping, none outside')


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


# =============================================================== the figure: the grants that are running
M0 = F.mi('1997-01')
NM = F.mi('2029-12') - M0 + 1                      # 396 months on the axis
END26 = F.mi('2027-01')                            # the line: end of December 2026 (boundary with January 2027)


def running_doc():
    D = F.derive(F.load())
    LW, GAPX, RM = 236, 8, 92                       # label column, gap, right margin for the line's labels
    PL = 28 + LW + GAPX                             # plot left (page x)
    PW = VW - 28 - RM - PL                          # plot width
    pm = PW / NM
    X = lambda m: (m - M0) * pm                     # x inside the plot for a month index (start of that month)
    v = {'track': 3.4, 'lgap': 0.9, 'rowmin': 11.3, 'rowpad': 1.9, 'name': 9.3, 'years': 9.1, 'strip': 42, 'ann': 12, 'cnt': 7.1, 'axis': 7.9, 'small': 7.1}
    # --- the record's bar rows must be the table's spans, one for one (the record holds the drawn set)
    rec_bars = {i[6:]: fields(i) for i in REC if i.startswith('R_bar_')}
    rows_html, nbar = [], 0
    long_rows = [fields(f'R_row{i}_name') for i in range(len([k for k in REC if k.startswith('R_row') and k.endswith('_name')]))]
    for i, fr in enumerate(long_rows):
        org = fr[f'long_rows/{i}/0']
        cls = fr[f'long_rows/{i}/1']
        spans = D['spans'][org]
        for j, s in enumerate(spans):
            if rec_bars.get(s[0], {}).get(f'spans/{org}/{j}') != s:
                raise SystemExit(f'FAIL: bar {s[0]} of {org}: record.tsv and input/tables/grant_spans.tsv differ')
        tracks, bars = [], []
        for gid, a, b in sorted(spans, key=lambda s: (s[1], s[2], s[0])):
            ma, mb = F.mi(a), F.mi(b)
            for li, end in enumerate(tracks):
                if end < ma:
                    tracks[li] = mb
                    break
            else:
                tracks.append(mb)
                li = len(tracks) - 1
            bars.append((gid, a, b, ma, mb, li))
        n = len(tracks)
        h = max(v['rowmin'], n * v['track'] + (n - 1) * v['lgap'] + 2 * v['rowpad'])
        top0 = (h - (n * v['track'] + (n - 1) * v['lgap'])) / 2
        bh = []
        for gid, a, b, ma, mb, li in bars:
            red = mb >= END26
            left, width = X(ma), max(0.9, (mb - ma + 1) * pm - 0.6)
            bh.append(f'<div class="bar" data-el="R_bar_{gid}" data-mark="bar" data-org="{escape(org)}" data-txt="{escape(REC["R_bar_" + gid]["text"])}" data-first="{a}" data-last="{b}" '
                      f'data-red="{int(red)}" style="left:{left:.3f}px;width:{width:.3f}px;top:{top0 + li * (v["track"] + v["lgap"]):.3f}px;height:{v["track"]}px;'
                      f'background:{ACCENT if red else GRAY}"></div>')
            nbar += 1
        note = el(f'R_row{i}_note', 'rnote') if f'R_row{i}_note' in REC else ''
        shape_attr = 'data-shape="%s"' % SHAPE[cls]
        rows_html.append(f'<div class="row" style="height:{h:.2f}px"><div class="rlab">{shape(cls, 6.2)}<span class="rname">{el(f"R_row{i}_name", "nm", attrs=shape_attr)}{note}</span>'
                         f'{el(f"R_row{i}_years", "yrs")}</div><div class="rplot">{"".join(bh)}</div></div>')
    if nbar != sum(1 for i in REC if i.startswith('R_bar_')):
        raise SystemExit('FAIL: not every bar of the record was drawn')
    # --- strip: organisations with a grant running, each year (all 184)
    peak = int(fields('R_peak')['peak_orgs'])
    cols = []
    for y in range(1997, 2030):
        c = int(REC[f'R_strip_{y}']['text'])
        hgt = v['strip'] * c / peak
        x0 = X(F.mi(f'{y}-01'))
        color = ACCENT if y >= 2027 else (INK2 if str(y) == fields('R_peak')['peak_year'] else GRAY)
        cols.append(f'<div class="col" data-mark="col" data-year="{y}" data-count="{c}" style="left:{x0 + 1:.3f}px;width:{12 * pm - 2:.3f}px;height:{hgt:.3f}px;background:{color}"></div>'
                    f'<div class="cnt{" pk" if str(y) == fields("R_peak")["peak_year"] else ""}" style="left:{x0:.3f}px;width:{12 * pm:.3f}px;bottom:{hgt + 1.5:.3f}px">'
                    f'{el(f"R_strip_{y}")}</div>')
    grid = ''.join(f'<div class="grid" style="left:{X(F.mi(f"{y}-01")):.3f}px"></div>' for y in (2000, 2005, 2010, 2015, 2020, 2025))
    axis = lambda side: ''.join(f'<div class="ax" style="left:{X(F.mi(f"{y}-01")) + (6 * pm if y in (1997, 2029) else 0):.3f}px">{el(f"R_axis{side}_{y}")}</div>'
                                for y in (1997, 2000, 2005, 2010, 2015, 2020, 2025, 2029))
    peak_right = PW - X(F.mi(f'{int(fields("R_peak")["peak_year"]) + 1}-01'))
    xt = X(END26)
    small = lambda pre, n: ''.join(f'{" · " if k else ""}{el(f"{pre}_{k}", "sn")}' for k in range(n))
    nA = sum(1 for i in REC if i.startswith('R_grpA_') and i[7:].isdigit())
    nB = sum(1 for i in REC if i.startswith('R_grpB_') and i[7:].isdigit())
    css = BASE_CSS + f"""
.chart{{position:relative;margin-top:8px}}
.band{{display:flex}} .lab{{width:{LW}px;flex:none}} .gap{{width:{GAPX}px;flex:none}} .pl{{width:{PW}px;flex:none;position:relative}} .rm{{width:{RM}px;flex:none;position:relative}}
.ann{{height:{v['ann']}px;position:relative}}
.strip{{height:{v['strip'] + 11}px;position:relative}}
.col{{position:absolute;bottom:0;border-radius:1px 1px 0 0}}
.cnt{{position:absolute;text-align:center;font-size:{v['cnt']}px;font-weight:600;color:{INK2};font-variant-numeric:tabular-nums;line-height:1}}
.cnt.pk{{font-weight:700;color:{INK};font-size:{v['cnt'] + 1.2}px}}
.shead{{font-size:9px;font-weight:600;line-height:1.3;color:{INK};padding-right:18px;align-self:flex-end;padding-bottom:1px}}
.peak{{position:absolute;right:{peak_right:.3f}px;bottom:1px;font-size:8.6px;font-weight:600;color:{INK};white-space:nowrap}}
.fut{{position:absolute;left:4px;bottom:0;font-size:7.9px;line-height:1.25;color:{ACCENT_INK};font-weight:600}}
.axb{{height:12px;position:relative}} .ax{{position:absolute;top:1px;transform:translateX(-50%);font-size:{v['axis']}px;color:{MUTED};font-variant-numeric:tabular-nums;line-height:1}}
.rhead{{display:flex;align-items:flex-end;height:20px;padding-bottom:2px}}
.rh{{font-size:8.2px;font-weight:600;line-height:1.25;color:{INK2};flex:1;padding-right:44px}} .yh{{font-size:8.2px;font-weight:600;color:{INK2};width:22px;text-align:right}}
.rows{{position:relative}}
.row{{display:flex;align-items:center;border-top:1px solid {HAIR}}} .row:last-child{{border-bottom:1px solid {HAIR}}}
.rlab{{width:{LW}px;flex:none;display:flex;align-items:center;gap:5px;height:100%}}
.rname{{flex:1;min-width:0;white-space:nowrap;overflow:hidden;font-size:{v['name']}px;line-height:1.2;display:flex;align-items:baseline}}
.nm{{font-size:{v['name']}px;font-weight:600;line-height:1}} .rnote{{font-size:{v['name'] - 1.6}px;color:{MUTED};margin-left:4px}}
.yrs{{font-size:{v['years']}px;font-weight:700;width:22px;text-align:right;font-variant-numeric:tabular-nums}}
.rplot{{width:{PW}px;margin-left:{GAPX}px;position:relative;height:100%}}
.bar{{position:absolute;border-radius:1px}}
.grid{{position:absolute;top:0;bottom:0;width:0;border-left:1px solid {HAIR}}}
.gridlayer{{position:absolute;left:{LW + GAPX}px;top:0;bottom:0;width:{PW}px;pointer-events:none}}
.end-line{{position:absolute;width:0;border-left:1.6px solid {INK};left:{LW + GAPX + xt - 0.8:.3f}px}}
.tlab{{position:absolute;left:{LW + GAPX + xt + 4:.3f}px;top:0;font-size:8.8px;font-weight:700;color:{INK};white-space:nowrap;line-height:1}}
.more{{margin-top:6px;font-size:{v['small']}px;line-height:1.3;color:{INK2}}}
.more .mh{{font-weight:700;color:{INK}}} .gh{{font-weight:700;color:{INK}}} .sn{{white-space:nowrap}}
.grp{{margin-top:2px}} .grp .sw{{width:14px;height:4px;margin-right:4px;vertical-align:middle;position:relative;top:-1px}}
"""
    leg = (f'<div class="legend"><span class="li"><span class="sw" style="background:{ACCENT}"></span>{el("R_leg_red")}</span>'
           f'<span class="li"><span class="sw" style="background:{GRAY}"></span>{el("R_leg_gray")}</span>'
           + ''.join(f'<span class="li">{shape(c, 6.4)}{el(f"R_leg_{k}")}</span>' for k, c in (('news', 'News outlet'), ('jo', 'Journalism organisation'), ('omp', 'Other media producer')))
           + f'<span class="li muted">{el("R_leg_cls")}</span></div>')
    body = f"""<div class="wrap">
{el('R_kicker', 'kick', 'div')}
{el('R_title', '', 'h1')}
{el('R_subtitle', 'sub', 'div')}
{leg}
<div class="chart" data-measure="chart">
 <div class="band ann"><div class="lab"></div><div class="gap"></div><div class="pl">{el('R_peak', 'peak', 'div')}</div><div class="rm"></div></div>
 <div class="band" data-measure="strip"><div class="lab shead" style="display:flex;justify-content:flex-start">{el('R_strip_head', '', 'div')}</div><div class="gap"></div>
  <div class="pl strip" data-strip-h="{v['strip']}" data-peak="{peak}" data-pm="{pm:.6f}">{''.join(cols)}</div><div class="rm">{el('R_future', 'fut', 'div')}</div></div>
 <div class="band axb"><div class="lab"></div><div class="gap"></div><div class="pl">{axis('t')}</div><div class="rm"></div></div>
 <div class="band"><div class="lab rhead">{el('R_rows_head', 'rh', 'div')}{el('R_years_head', 'yh', 'div')}</div><div class="gap"></div><div class="pl"></div></div>
 <div class="rows" data-measure="rows" data-pm="{pm:.6f}" data-m0="1997-01" data-line="2027-01"><div class="gridlayer">{grid}</div>{''.join(rows_html)}</div>
 <div class="band axb"><div class="lab"></div><div class="gap"></div><div class="pl">{axis('b')}</div><div class="rm"></div></div>
 <div class="end-line" data-measure="endline" style="top:0;bottom:0"></div>
 {el('R_line_end2026', 'tlab', 'div')}
</div>
<div class="more" data-measure="more">{el('R_more_head', 'mh', 'span')}
 <div class="grp"><span class="sw" style="background:{ACCENT}"></span>{el('R_grpA_head', 'gh')} {small('R_grpA', nA)}</div>
 <div class="grp"><span class="sw" style="background:{GRAY}"></span>{el('R_grpB_head', 'gh')} {small('R_grpB', nB)}</div></div>
<div class="notes" data-measure="notes">{el('R_note0')} {el('R_note1')} {el('R_note2')}</div>
<footer data-measure="foot">{el('R_foot0', '', 'div')}{el('R_foot1', '', 'div')}</footer>
</div>"""
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{css}</style></head><body>{body}</body></html>'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=['running'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--page-only', action='store_true')
    a = ap.parse_args()
    doc = running_doc()
    if a.page_only:
        write_page(doc, Path(a.out))
    else:
        render(doc, Path(a.out), None)
