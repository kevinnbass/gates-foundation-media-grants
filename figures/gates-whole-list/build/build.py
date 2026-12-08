#!/usr/bin/env python3
"""Builds the two pictures from record.tsv (every text element and every mark's value; nothing printed is typed here) with the
repository's fonts/. Writes <out>/figure.html and <out>/figure_2.html; without --page-only also figure.png and figure_2.png
(3000 pixels wide) with 1600, 1200 and 560 copies, and elements.tsv. Fails on a page that overflows, a text outside the canvas, two
texts that overlap or a clipped text. Run from the repository root:
  python3 -I -B figures/gates-whole-list/build/build.py --out <folder> [--page-only]
The browser is Playwright's own Chromium unless POSTED_CHROMIUM names an executable. The folder given to --out must be new or empty.
Removes nothing itself; the browser makes and removes its own profile folder under the system temporary folder."""
import argparse, csv, json, os, sys
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER, INK, INK2, MUTED, RULE, HAIR = '#FAF9F5', '#141413', '#3D3A35', '#656157', '#E1DCD0', '#EAE5DA'
ACCENT, ACCENT_INK, GRAY, PALE, DARK = '#C8321F', '#9A3E20', '#B3AC9E', '#E9E4D9', '#4A463F'
VW, DPR = 1000, 3
VH = {1: 1440, 2: 1124}
BAND_PX_PER_PCT = 8.5   # picture 2's size bands: 39.6% (the longest) is 336.6 css px, 1009.8 px at 3x, with room for its label in the 470 px column


def load_record(p):
    with open(p, encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE, quotechar=None))
    return {r['id']: r for r in rows}


def font_css(fonts):
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf')):
        data = b64encode((fonts / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


def css(vh):
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{VW}px;height:{vh}px;background:{PAPER};color:{INK};font-family:'Inter';-webkit-font-smoothing:antialiased}}
.wrap{{width:{VW}px;height:{vh}px;padding:24px 30px 14px;display:flex;flex-direction:column;overflow:hidden}}
.kick{{font-size:10px;font-weight:600;letter-spacing:1.1px;color:{ACCENT_INK};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;font-size:29px;line-height:1.13;letter-spacing:-0.3px;margin-top:7px;color:{INK}}}
.sub{{font-size:11.4px;line-height:1.36;color:{INK2};margin-top:7px}}
.tiles{{display:flex;gap:0;margin-top:12px;border-top:2px solid {INK};border-bottom:1px solid {RULE}}}
.tile{{flex:1 1 auto;padding:7px 12px 7px 0;margin-right:12px;border-right:1px solid {RULE}}}
.tile:last-child{{border-right:none;margin-right:0}}
.tv{{display:block;font-size:19px;font-weight:700;line-height:1.15;color:{INK};white-space:nowrap}}
.tl{{display:block;font-size:9.4px;color:{MUTED};margin-top:2px}}
.whole{{margin-top:11px}}
.wh{{display:flex;justify-content:space-between;font-size:10.4px;font-weight:600}}
.wh .r{{color:{INK}}}
.wbar{{position:relative;height:22px;margin-top:5px;display:flex}}
.seg{{height:22px}}
.wlab{{position:relative;height:13px;margin-top:3px;font-size:9.6px;font-weight:600}}
.wlab span{{position:absolute;top:0;white-space:nowrap}}
.legend{{display:flex;flex-wrap:wrap;align-items:center;column-gap:14px;row-gap:3px;margin-top:10px;font-size:9.4px;color:{INK2}}}
.li{{display:inline-flex;align-items:center;gap:5px}}
.sw{{display:inline-block;width:22px;height:8px;border-radius:1px}}
.grid1{{display:grid;grid-template-columns:30px 318px 216px 118px 104px 48px 68px;column-gap:6px;align-items:center}}
.heads{{margin-top:9px;padding-bottom:3px;border-bottom:1px solid {INK};font-size:8.8px;font-weight:600;color:{MUTED}}}
.heads span{{white-space:nowrap}}
.row{{border-bottom:1px solid {HAIR};padding:2.0px 0}}
.pl{{font-size:10px;color:{MUTED};text-align:right}}
.nm{{font-size:10.8px;font-weight:600;white-space:nowrap;overflow:hidden}}
.barc{{height:11px;position:relative}}
.bar{{position:absolute;left:0;top:0;height:11px;border-radius:0 1px 1px 0}}
.am{{font-size:10.4px;font-weight:600;text-align:right;white-space:nowrap}}
.gy{{font-size:9.4px;color:{INK2};white-space:nowrap}}
.pc{{font-size:10px;text-align:right;white-space:nowrap}}
.rn{{font-size:10px;text-align:right;white-space:nowrap;color:{MUTED}}}
.note{{grid-column:2 / span 4;font-size:8.2px;line-height:1.25;color:{ACCENT_INK};margin-top:1px}}
.big .nm{{color:{INK}}}
.big .pc,.big .am{{color:{ACCENT_INK}}}
footer{{margin-top:auto;padding-top:6px;border-top:1px solid {RULE};font-size:8.4px;line-height:1.36;color:{MUTED}}}
footer div{{margin-top:1px}}
footer .src{{color:{INK2};font-weight:600;margin-top:3px}}
.ph{{font-size:12.5px;font-weight:700;margin-top:14px;padding-bottom:4px;border-bottom:1px solid {INK}}}
.grid2a{{display:grid;grid-template-columns:200px 470px 1fr;column-gap:10px;align-items:center}}
.band{{padding:6px 0;border-bottom:1px solid {HAIR}}}
.bl{{font-size:11px;font-weight:600;white-space:nowrap}}
.bb{{display:flex;flex-direction:column;gap:3px}}
.bpair{{display:flex;align-items:center;gap:6px;height:13px}}
.b2{{height:12px;border-radius:0 1px 1px 0;flex:none}}
.bv{{font-size:9.8px;white-space:nowrap}}
.bn{{font-size:9.6px;color:{MUTED};white-space:nowrap}}
.grid2b{{display:grid;grid-template-columns:30px 354px 78px 256px 112px 80px;column-gap:8px;align-items:center}}
.r2{{border-bottom:1px solid {HAIR};padding:2.2px 0}}
.dt{{font-size:10px;color:{INK2};white-space:nowrap}}
.sum{{font-size:10.4px;font-weight:600;margin-top:6px}}
"""


LAYOUT_JS = """(dims) => {
  const [W, H] = dims, bad = [], info = {};
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 0.5 || wrap.scrollWidth > wrap.clientWidth + 0.5) bad.push('page overflows by ' + (wrap.scrollHeight - wrap.clientHeight) + ' px');
  const texts = [...document.querySelectorAll('[data-el]')].filter(e => !e.dataset.mark);
  const boxes = [];
  for (const e of texts) {
    const range = document.createRange(); range.selectNodeContents(e);
    const rs = [...range.getClientRects()].filter(r => r.width > 0.5);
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
  // every band bar of picture 2 is drawn at its set width (value x one scale), to the layout's unit of 1/64 px: nothing shrank; its label stays inside the bar column
  for (const e of document.querySelectorAll('.b2[data-mark]')) {
    const set = parseFloat(e.style.width), got = e.getBoundingClientRect().width;
    if (Math.abs(set - got) > 1 / 64 + 1e-9) bad.push('band bar shrunk: ' + e.dataset.el + ' set ' + set + ' drawn ' + got);
    const lab = e.nextElementSibling.getBoundingClientRect(), cell = e.closest('.bb').getBoundingClientRect();
    if (lab.right > cell.right + 0.01) bad.push('band label outside its column: ' + e.nextElementSibling.dataset.el);
  }
  const foot = document.querySelector('footer').getBoundingClientRect();
  const prev = document.querySelector('footer').previousElementSibling.getBoundingClientRect();
  info.free_above_foot = Math.round((foot.top - prev.bottom) * 10) / 10;
  return [bad, info];
}"""


def page1(R, fonts):
    T = lambda i: escape(R[i]['text'])
    el = lambda i, cls='', tag='span', style='': f'<{tag} class="{cls}" data-el="{i}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{T(i)}</{tag}>'
    mk = lambda i, style, cls='': f'<span class="{cls}" data-el="{i}" data-mark="1" data-val="{R[i]["value"]}" style="{style}"></span>'
    h = [f'<!doctype html><html><head><meta charset="utf-8"><style>{font_css(fonts)}{css(VH[1])}</style></head><body><div class="wrap">']
    h.append(el('k1', 'kick', 'div'))
    h.append(el('t1', '', 'h1'))
    h.append(el('s1', 'sub', 'div'))
    h.append('<div class="tiles">')
    for a in ('grants', 'usd', 'names', 'dates', 'upd'):
        h.append(f'<div class="tile">{el(f"tile_{a}_v", "tv")}{el(f"tile_{a}_l", "tl")}</div>')
    h.append('</div>')
    tot = int(R['whole_m11']['value']) + int(R['whole_m40']['value']) + int(R['whole_mrest']['value'])
    W = VW - 60
    w11 = W * int(R['whole_m11']['value']) / tot
    w40 = W * int(R['whole_m40']['value']) / tot
    wrest = W - w11 - w40
    h.append(f'<div class="whole"><div class="wh">{el("whole_h")}{el("whole_l40sum", "r")}</div><div class="wbar">')
    h.append(mk('whole_m11', f'width:{w11:.3f}px;background:{ACCENT}', 'seg'))
    h.append(mk('whole_m40', f'width:{w40:.3f}px;background:{GRAY}', 'seg'))
    h.append(mk('whole_mrest', f'width:{wrest:.3f}px;background:{PALE}', 'seg'))
    h.append(f'</div><div class="wlab">{el("whole_l11", "", "span", f"left:0;color:{ACCENT_INK}")}{el("whole_l40", "", "span", f"left:{w11 + 4:.3f}px;color:{INK2}")}'
             f'{el("whole_lrest", "", "span", f"right:0;color:{MUTED}")}</div></div>')
    h.append(f'<div class="legend"><span class="li"><span class="sw" style="background:{ACCENT}"></span>{el("lg_red")}</span>'
             f'<span class="li"><span class="sw" style="background:{GRAY}"></span>{el("lg_gray")}</span><span class="li">{el("lg_apart")}</span></div>')
    h.append('<div class="grid1 heads">' + el('h_place', 'pl') + el('h_name') + el('h_bar', '', 'span', 'grid-column:span 2') + el('h_grants') + el('h_pct', 'pc') + el('h_run', 'pc') + '</div>')
    mx = int(R['r1_bar']['value'])
    BW = 216
    for p in range(1, 41):
        v = int(R[f'r{p}_bar']['value'])
        big = v >= 10**9
        h.append(f'<div class="grid1 row{" big" if big else ""}">')
        h.append(el(f'r{p}_place', 'pl'))
        h.append(el(f'r{p}_name', 'nm'))
        h.append(f'<div class="barc">{mk(f"r{p}_bar", f"width:{BW * v / mx:.3f}px;background:{ACCENT if big else GRAY}", "bar")}</div>')
        h.append(el(f'r{p}_usd', 'am'))
        h.append(el(f'r{p}_grants', 'gy'))
        h.append(el(f'r{p}_pct', 'pc'))
        h.append(el(f'r{p}_run', 'rn'))
        if f'r{p}_note' in R:
            h.append(el(f'r{p}_note', 'note', 'div'))
        h.append('</div>')
    h.append('<footer>' + ''.join(el(i, '', 'div') for i in ('f1_a', 'f1_b', 'f1_c')) + el('f1_src', 'src', 'div') + '</footer>')
    h.append('</div></body></html>')
    return ''.join(h)


def page2(R, fonts):
    T = lambda i: escape(R[i]['text'])
    el = lambda i, cls='', tag='span', style='': f'<{tag} class="{cls}" data-el="{i}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{T(i)}</{tag}>'
    mk = lambda i, style, cls='': f'<span class="{cls}" data-el="{i}" data-mark="1" data-val="{R[i]["value"]}" style="{style}"></span>'
    h = [f'<!doctype html><html><head><meta charset="utf-8"><style>{font_css(fonts)}{css(VH[2])}</style></head><body><div class="wrap">']
    h.append(el('k2', 'kick', 'div'))
    h.append(el('t2', '', 'h1'))
    h.append(el('s2', 'sub', 'div'))
    h.append('<div class="tiles">')
    for a in ('med', 'one', 'big'):
        h.append(f'<div class="tile">{el(f"tile2_{a}_v", "tv")}{el(f"tile2_{a}_l", "tl")}</div>')
    h.append('</div>')
    h.append(el('a_head', 'ph', 'div'))
    h.append(f'<div class="legend"><span class="li"><span class="sw" style="background:{GRAY}"></span>{el("lg2_g")}</span>'
             f'<span class="li"><span class="sw" style="background:{ACCENT}"></span>{el("lg2_d")}</span></div>')
    # one scale for all ten bars (share of the grants and share of the dollars alike): BAND_PX_PER_PCT css px per percentage point,
    # set as a fixed size that cannot shrink (.b2 flex:none); the layout test fails if any drawn width differs from width = value x scale
    S = BAND_PX_PER_PCT
    for j in range(5):
        g = float(R[f'z{j}_gbar']['value']); d = float(R[f'z{j}_dbar']['value'])
        h.append(f'<div class="grid2a band">{el(f"z{j}_band", "bl")}<div class="bb">'
                 f'<div class="bpair">{mk(f"z{j}_gbar", f"width:{g * S:.3f}px;background:{GRAY}", "b2")}{el(f"z{j}_gl", "bv")}</div>'
                 f'<div class="bpair">{mk(f"z{j}_dbar", f"width:{d * S:.3f}px;background:{ACCENT}", "b2")}{el(f"z{j}_dl", "bv", "span", f"color:{ACCENT_INK};font-weight:600")}</div>'
                 f'</div>{el(f"z{j}_nl", "bn")}</div>')
    h.append(el('b_head', 'ph', 'div'))
    h.append('<div class="grid2b heads">' + el('bh_place', 'pl') + el('bh_name') + el('bh_date') + el('bh_usd', '', 'span', 'grid-column:span 2') + el('bh_pct', 'pc', 'span', 'justify-self:end;width:max-content') + '</div>')
    mx = int(R['g1_bar']['value'])
    for p in range(1, 26):
        v = int(R[f'g{p}_bar']['value'])
        h.append(f'<div class="grid2b r2">{el(f"g{p}_place", "pl")}{el(f"g{p}_name", "nm")}{el(f"g{p}_date", "dt")}'
                 f'<div class="barc">{mk(f"g{p}_bar", f"width:{250 * v / mx:.3f}px;background:{ACCENT}", "bar")}</div>{el(f"g{p}_usd", "am")}{el(f"g{p}_pct", "pc")}</div>')
    h.append(el('b_sum', 'sum', 'div'))
    h.append('<footer>' + ''.join(el(i, '', 'div') for i in ('f2_a', 'f2_b', 'f2_c')) + el('f2_src', 'src', 'div') + '</footer>')
    h.append('</div></body></html>')
    return ''.join(h)


def render(doc, vh, chrome):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=['--disable-crash-reporter']) if chrome else p.chromium.launch()
        page = b.new_page(viewport={'width': VW, 'height': vh}, device_scale_factor=DPR)
        page.set_content(doc)
        ok = page.evaluate("""async () => { for (const f of ['700 20px "Noto Serif"', '400 12px "Inter"', '500 12px "Inter"', '600 12px "Inter"', '700 12px "Inter"'])
             await document.fonts.load(f); await document.fonts.ready;
             return document.fonts.check('700 20px "Noto Serif"') && document.fonts.check('600 12px "Inter"') && document.fonts.check('400 12px "Inter"'); }""")
        if not ok:
            raise SystemExit('FAIL: embedded fonts not applied')
        bad, info = page.evaluate(LAYOUT_JS, [VW, vh])
        els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.dataset.mark ? '' : e.textContent, e.dataset.val || ''])")
        png = page.screenshot(animations='disabled')
        version = b.version
        b.close()
    return bad, info, els, png, version


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--page-only', action='store_true')
    ap.add_argument('--out', required=True)
    ap.add_argument('--record', default=str(HERE.parent / 'record.tsv'))
    ap.add_argument('--fonts', default='fonts')
    ap.add_argument('--chrome', default=os.environ.get('POSTED_CHROMIUM') or None)
    a = ap.parse_args()
    R = load_record(a.record)
    out = Path(a.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f'build.py: {out} exists and is not empty; give a new folder (nothing is overwritten)')
    out.mkdir(parents=True, exist_ok=True)
    pages = {1: page1(R, Path(a.fonts)), 2: page2(R, Path(a.fonts))}
    names = {1: 'figure', 2: 'figure_2'}
    for k, doc in pages.items():
        (out / f'{names[k]}.html').write_text(doc, encoding='utf-8')
    if a.page_only:
        print('pages written'); return 0
    from PIL import Image
    elements = []
    fails = []
    for k, doc in pages.items():
        bad, info, els, png, version = render(doc, VH[k], a.chrome)
        print(f'image {k}: renderer {version}; measured {json.dumps(info)}')
        if bad:
            fails.append(f'image {k}: ' + '; '.join(bad[:25]))
        with Image.open(BytesIO(png)) as im:
            assert im.size == (VW * DPR, VH[k] * DPR), im.size
            im.save(out / f'{names[k]}.png', optimize=False)
            for w in (1600, 1200, 560):
                im.convert('RGB').resize((w, round(w * im.size[1] / im.size[0])), Image.Resampling.LANCZOS).save(out / f'{names[k]}_{w}.png')
        for i, txt, val in els:
            r = R[i]
            elements.append([i, str(k), r['kind'], txt if txt else '', val, r['facts']])
    with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as fh:
        fh.write('element_id\timage\tkind\ttext_as_drawn\tmark_value\tfacts\n')
        for e in elements:
            fh.write('\t'.join(e) + '\n')
    if fails:
        print('FAIL: layout: ' + ' | '.join(fails)); return 1
    print(f'built: {len(elements)} elements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
