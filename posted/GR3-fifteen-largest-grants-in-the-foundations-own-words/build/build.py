"""Builds the two figures (the fifteen largest grants, and the four regions) from the record only: every text and number drawn is a record row (by id); the bar
lengths and flow widths are record values. House manner of the posted Gates figure (Noto Serif Bold title, Inter text, warm paper).
Renders HTML with Playwright, fails on overflow, text outside the canvas, or two text elements that overlap, and writes
out/<name>/figure.png (full size), figure_1200.png, figure_560.png, figure.html and elements.tsv (element, kind, text, record id).
Run from the repository root:
  python3 -I -B posted/GR3-fifteen-largest-grants-in-the-foundations-own-words/build/build.py --out <folder> [--page-only]
Changed for the public repository (each change listed in REPRODUCE.md): this copy builds the figure 'own_words' only; the record is read from
input/record_as_drawn.tsv (the original record, rows of this figure, columns id and text_or_value) by the read_record function
copied here from the original verify.py; FONTS is the repository's fonts/ folder; output folder and --page-only (write the page, no
browser); the browser is Playwright's own Chromium unless POSTED_CHROMIUM names an executable; TMPDIR is left to the caller when
POSTED_TMPDIR is set."""
import os, sys
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
OUT = None   # the output folder, set from --out


def read_record(path=HERE.parent / 'input' / 'record_as_drawn.tsv'):
    lines = Path(path).read_text(encoding='utf-8').splitlines()
    head = lines[0].split('\t')
    rec = {}
    for ln in lines[1:]:
        parts = ln.split('\t')
        row = dict(zip(head, parts))
        rec[row['id']] = row
    return rec

PAPER, INK, INK2, MUTED, RULE = '#FAF9F5', '#141413', '#4A4843', '#656157', '#E1DCD0'
RED = '#B3301C'          # the one accent: the words that say most (figure 1); based outside the region (figure 2)
RED_LIGHT = '#E8B4A8'    # the same, for the smaller ASIA flow
GRAY, GRAY_LIGHT = '#A9A397', '#D6D1C6'   # based in the region (emphasis gray: highlight one, gray the rest)
BAR = '#8C8579'          # dollar bars of figure 1: neutral, so the red words carry the eye
CLASS = {'News outlet': ('#C96442', 'circle'), 'Journalism organisation': ('#3A6EA5', 'square'), 'Other media producer': ('#B8962E', 'diamond')}
FONTS = HERE.parents[2] / 'fonts'


def font_css():
    out = []
    for fam, fn, w, kind in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-Medium.otf', 500, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                             ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('Noto Serif', 'NotoSerif-Bold.ttf', 700, 'ttf'), ('Noto Serif', 'NotoSerif-Regular.ttf', 400, 'ttf')):
        data = b64encode((FONTS / fn).read_bytes()).decode('ascii')
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/{kind};base64,{data}) format('{'opentype' if kind == 'otf' else 'truetype'}');font-display:block}}")
    return ''.join(out)


def marker(cls, size, el=None):
    color, shape = CLASS[cls]
    r = {'circle': '50%', 'square': '2px', 'diamond': '2px'}[shape]
    rot = 'transform:rotate(45deg) scale(.8);' if shape == 'diamond' else ''
    return f'<span class="mk" data-class="{escape(cls)}"{f" data-mk={chr(34)}{el}{chr(34)}" if el else ""} style="width:{size}px;height:{size}px;background:{color};border-radius:{r};{rot}"></span>'


# ------------------------------------------------------------------ figure 1: the fifteen largest grants in the foundation's own words
def own_words_html(R):
    t = lambda i: R[i]['text_or_value']
    rows = []
    vmax = max(int(t(f'W{n}_usd_value')) for n in range(1, 16))
    for n in range(1, 16):
        q = t(f'W{n}_quote')
        acc = t(f'W{n}_accent')
        k = q.index(acc)
        qh = escape(q[:k]) + f'<b class="acc" data-el="r{n}_accent">{escape(acc)}</b>' + escape(q[k + len(acc):])
        note = f' <span class="ex" data-el="r{n}_note">{escape(t(f"W{n}_note"))}</span>' if f'W{n}_note' in R else ''
        w = int(t(f'W{n}_usd_value')) / vmax
        rows.append(f"""<div class="row">
 <div class="rk" data-el="r{n}_place">{escape(t(f'W{n}_place'))}</div>
 <div class="who"><div class="nml">{marker(t(f'W{n}_class'), 11, f'r{n}')}<span class="nm"><span data-el="r{n}_org">{escape(t(f'W{n}_org'))}</span>{note}</span></div>
  <div class="aml"><span class="dt" data-el="r{n}_date">{escape(t(f'W{n}_date'))}</span><span class="track"><span class="bar" data-value="{int(t(f'W{n}_usd_value'))}" style="width:{100 * w:.4f}%"></span></span><span class="am" data-el="r{n}_usd">{escape(t(f'W{n}_usd'))}</span></div></div>
 <div class="q" data-el="r{n}_quote">{qh}</div></div>""")
    legend = (f'<div class="legend"><span class="li">{marker("News outlet", 12)}<span data-el="legend_news">{escape(t("W_legend_news"))}</span></span>'
              f'<span class="li">{marker("Journalism organisation", 12)}<span data-el="legend_journ">{escape(t("W_legend_journ"))}</span></span>'
              f'<span class="li">{marker("Other media producer", 12)}<span data-el="legend_other">{escape(t("W_legend_other"))}</span></span>'
              f'<span class="li lw" data-el="legend_whose">{escape(t("W_legend_whose"))}</span></div>')
    style = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:875px;height:1000px;background:{PAPER};color:{INK};font-family:'Inter'}}
.wrap{{width:875px;height:1000px;padding:26px 30px 14px;display:flex;flex-direction:column}}
.kick{{font-size:11.5px;font-weight:600;letter-spacing:1.4px;color:{RED};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;font-size:30px;line-height:1.13;letter-spacing:-0.3px;margin-top:7px}}
.sub{{font-size:13px;line-height:1.36;color:{INK2};margin-top:8px}}
.legend{{display:flex;flex-wrap:wrap;align-items:center;gap:18px;margin-top:9px;font-size:12px;font-weight:600;color:{INK}}}
.li{{display:flex;align-items:center}} .lw{{font-weight:400;color:{MUTED}}}
.mk{{display:inline-block;flex:none;margin-right:6px}}
.whose{{margin-top:10px;font-size:12.5px;font-weight:600;color:{INK};border-bottom:2px solid {INK};padding-bottom:5px}}
.list{{flex:1;display:flex;flex-direction:column;justify-content:space-between;min-height:0;margin-top:2px}}
.row{{display:grid;grid-template-columns:24px 268px 1fr;column-gap:12px;align-items:center;border-bottom:1px solid {RULE};padding:3px 0;flex:1}}
.row:last-child{{border-bottom:none}}
.rk{{font-size:15px;font-weight:700;color:{MUTED};text-align:right;font-variant-numeric:tabular-nums}}
.nml{{display:flex;align-items:center;font-size:13.5px;font-weight:600;line-height:1.15}}
.nm{{min-width:0}} .ex{{font-weight:400;color:{MUTED};font-size:11.5px}}
.aml{{display:flex;align-items:center;margin-top:3px}}
.dt{{font-size:11.5px;color:{MUTED};width:68px;flex:none;margin-left:17px}}
.track{{width:100px;flex:none;display:flex;align-items:center}}
.bar{{display:block;height:9px;background:{BAR};border-radius:0 3px 3px 0}}
.am{{font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums;margin-left:8px;white-space:nowrap}}
.q{{font-family:'Noto Serif';font-weight:400;font-size:12.6px;line-height:1.3;color:{INK2}}}
.acc{{font-weight:700;color:{RED}}}
footer{{margin-top:6px;padding-top:6px;border-top:2px solid {RULE};font-size:10.2px;line-height:1.34;color:{MUTED}}}
footer div:nth-child(2){{color:{INK};font-weight:600}}
"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body><div class="wrap">
<div class="kick" data-el="kicker">{escape(t('W_kicker'))}</div>
<h1 data-el="title">{escape(t('W_title'))}</h1>
<div class="sub" data-el="subtitle">{escape(t('W_subtitle'))}</div>{legend}
<div class="whose" data-el="whose">{escape(t('W_whose'))}</div>
<div class="list">{''.join(rows)}</div>
<footer><div data-el="foot_bbcma">{escape(t('W_foot_bbcma'))}</div><div data-el="foot_commit">{escape(t('W_foot_commit'))}</div><div data-el="foot_source">{escape(t('W_foot_source'))}</div></footer>
</div></body></html>"""


OWN_WORDS_SRC = {'kicker': 'W_kicker', 'title': 'W_title', 'subtitle': 'W_subtitle', 'whose': 'W_whose', 'legend_news': 'W_legend_news', 'legend_journ': 'W_legend_journ',
                 'legend_other': 'W_legend_other', 'legend_whose': 'W_legend_whose', 'foot_bbcma': 'W_foot_bbcma', 'foot_commit': 'W_foot_commit', 'foot_source': 'W_foot_source'}
for _n in range(1, 16):
    OWN_WORDS_SRC.update({f'r{_n}_{k}': f'W{_n}_{k}' for k in ('place', 'org', 'note', 'date', 'usd', 'quote', 'accent')})


# ------------------------------------------------------------------ figure 2: four regions, the share
# to grantees the list locates in the region a grant is labelled as serving, and where the rest is located (AFRICA, ASIA), with the largest organisations
REGS = ['AMERICA', 'EUROPE', 'AFRICA', 'ASIA']
STORY_REGS = ('AFRICA', 'ASIA')    # where the outside part is drawn in the accent color
GROUPS = {'AFRICA': ['Africa', 'United States', 'United Kingdom', 'Other Europe', 'Asia and the Pacific'],
          'ASIA': ['Asia and the Pacific', 'United Kingdom', 'United States', 'Africa', 'Other Europe']}   # the region's own group first, then largest first
LOCAL = {'AFRICA': 'Africa', 'ASIA': 'Asia and the Pacific'}
NNAMES = {('AFRICA', 'Africa'): 4, ('AFRICA', 'United States'): 4, ('AFRICA', 'United Kingdom'): 4, ('AFRICA', 'Other Europe'): 4, ('AFRICA', 'Asia and the Pacific'): 2,
          ('ASIA', 'Asia and the Pacific'): 3, ('ASIA', 'United Kingdom'): 3, ('ASIA', 'United States'): 3, ('ASIA', 'Africa'): 1, ('ASIA', 'Other Europe'): 2}
GRAY_IN, GRAY_OUT = '#9F988B', '#D9D4C9'


def africa_html(R):
    t = lambda i: R[i]['text_or_value']
    v = lambda i: float(t(i))
    W, H = 1500, 1500
    rows = []
    for reg in REGS:
        story = reg in STORY_REGS
        tot = v(f'B_{reg}_total')
        segs = [f'<div class="seg" data-part="{reg} in" data-value="{t(f"B_{reg}_in")}" style="flex:{v(f"B_{reg}_in") / tot:.8f};background:{GRAY_IN}"></div>']
        if story:
            outs = [g for g in GROUPS[reg] if g != LOCAL[reg]]
            outs = sorted(outs, key=lambda g: -v(f"B_{reg}_{g.replace(' ', '_')}_usd"))
            for g in outs:
                key = f"{reg}_{g.replace(' ', '_')}"
                frac = v(f'B_{key}_usd') / tot
                lab = f'<span class="sl" data-el="{reg}_seg_{g.replace(" ", "_")}">{escape(g)}</span>' if frac * 996 >= 150 else ''
                segs.append(f'<div class="seg out" data-part="{reg} out {escape(g)}" data-value="{t(f"B_{key}_usd")}" style="flex:{frac:.8f};background:{RED}">{lab}</div>')
        else:
            segs.append(f'<div class="seg" data-part="{reg} out" data-value="{t(f"B_{reg}_out")}" style="flex:{v(f"B_{reg}_out") / tot:.8f};background:{GRAY_OUT}"></div>')
        head = t(f'B_{reg}_head')
        k = head.index(' ')
        cap = (f'<div class="cap"><span class="sw" style="background:{GRAY_IN}"></span><span data-el="{reg}_lab_in">{escape(t(f"B_{reg}_lab_in"))}</span>'
               f'<b class="cv" data-el="{reg}_in_usd">{escape(t(f"B_{reg}_in_txt"))}</b></div>'
               f'<div class="cap{" co" if story else ""}"><span class="sw" style="background:{RED if story else GRAY_OUT}"></span><span data-el="{reg}_lab_out">{escape(t(f"B_{reg}_lab_out"))}</span>'
               f'<b class="cv" data-el="{reg}_out_usd">{escape(t(f"B_{reg}_out_txt"))}</b></div>')
        block = ''
        if story:
            lines = []
            for g in GROUPS[reg]:
                key = f"{reg}_{g.replace(' ', '_')}"
                names = []
                for j in range(NNAMES[(reg, g)]):
                    org = t(f'B_{key}_{j}_org')
                    extra = f' <span class="ex" data-el="{key}_{j}_extra">{escape(t("B_mark_not_bbc"))}</span>' if org == 'BBC Media Action' else ''
                    names.append(f'<span class="fo"><span data-el="{key}_{j}_org">{escape(org)}</span>{extra} <b data-el="{key}_{j}_usd">{escape(t(f"B_{key}_{j}_usd"))}</b></span>')
                col = GRAY_IN if g == LOCAL[reg] else RED
                lines.append(f'<div class="gl"><div class="gh"><span class="sq" style="background:{col}"></span><span data-el="{key}_lead">{escape(t(f"B_{key}_lead"))}</span></div>'
                             f'<div class="gn" data-el="{key}_names">{" · ".join(names)}</div></div>')
            block = f'<div class="brk"><div class="bh" data-el="{reg}_where_head">{escape(t("B_head_where"))}</div>{"".join(lines)}</div>'
        rows.append(f"""<div class="row{' st' if story else ''}">
 <div class="rg" data-el="{reg}_head"><span class="rn">{escape(head[:k])}</span> <span class="rd">{escape(head[k + 1:])}</span></div>
 <div class="big{' bs' if story else ''}" data-el="{reg}_share_in">{escape(t(f'B_{reg}_share_in'))}</div>
 <div class="barcol"><div class="bar">{''.join(segs)}</div>{cap}</div></div>{block}""")
    legend = (f'<div class="legend"><span class="li"><span class="sw2" style="background:{GRAY_IN}"></span><span data-el="legend_in">{escape(t("B_legend_in"))}</span></span>'
              f'<span class="li"><span class="sw2" style="background:{RED}"></span><span class="sw2" style="background:{GRAY_OUT}"></span><span data-el="legend_out">{escape(t("B_legend_out"))}</span></span></div>')
    style = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{PAPER};color:{INK};font-family:'Inter'}}
.wrap{{width:{W}px;height:{H}px;padding:40px 52px 22px;display:flex;flex-direction:column}}
.kick{{font-size:19px;font-weight:600;letter-spacing:2px;color:{RED};text-transform:uppercase}}
h1{{font-family:'Noto Serif';font-weight:700;font-size:43px;line-height:1.12;letter-spacing:-0.5px;margin-top:10px}}
.sub{{font-size:20px;line-height:1.36;color:{INK2};margin-top:12px}}
.legend{{display:flex;flex-wrap:wrap;align-items:center;gap:34px;margin-top:14px;font-size:18px;font-weight:600}}
.li{{display:flex;align-items:center;gap:6px}} .sw2{{width:22px;height:22px;border-radius:4px;display:inline-block}} .li .sw2:last-of-type{{margin-right:6px}}
.heads{{display:grid;grid-template-columns:220px 190px 1fr;white-space:nowrap;margin-top:22px;font-size:16px;font-weight:700;letter-spacing:1.2px;color:{MUTED};border-bottom:2px solid {RULE};padding-bottom:6px}}
.chart{{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;min-height:0}}
.row{{display:grid;grid-template-columns:220px 190px 1fr;align-items:start}}
.rg{{padding-top:2px}} .rn{{display:block;font-size:31px;font-weight:800;letter-spacing:1px;line-height:1.05}} .rd{{display:block;font-family:'Noto Serif';font-weight:700;font-size:21px;color:{INK2};margin-top:4px}}
.big{{font-family:'Noto Serif';font-weight:700;font-size:62px;line-height:1;color:{INK2};padding-top:0}}
.big.bs{{color:{INK}}}
.bar{{display:flex;gap:2px;height:60px;border-radius:0 4px 4px 0;overflow:hidden}}
.seg{{height:100%;display:flex;align-items:center;justify-content:center;min-width:0}} .seg:last-child{{border-radius:0 4px 4px 0}}
.sl{{color:#fff;font-size:18px;font-weight:700;white-space:nowrap}}
.cap{{display:flex;align-items:center;font-size:18px;font-weight:600;color:{INK2};margin-top:6px;line-height:1.2}}
.cap .sw{{width:14px;height:14px;border-radius:3px;display:inline-block;margin-right:8px;flex:none}}
.cap .cv{{margin-left:10px;color:{INK};font-weight:800}}
.cap.co{{color:{RED};font-weight:700}} .cap.co .cv{{color:{RED}}}
.brk{{margin:12px 0 0 0;border-left:3px solid {RED};padding-left:16px}}
.bh{{font-size:15px;font-weight:700;letter-spacing:1.4px;color:{MUTED};margin-bottom:5px}}
.gl{{display:grid;grid-template-columns:470px 1fr;column-gap:12px;font-size:16px;line-height:1.3;padding:2px 0}}
.gh{{display:flex;align-items:baseline;font-weight:700}} .sq{{width:11px;height:11px;border-radius:2px;display:inline-block;margin-right:8px;flex:none}}
.gn{{color:{INK2}}} .fo{{white-space:nowrap}} .fo b{{color:{INK};font-weight:700}} .ex{{color:{MUTED};font-size:14.5px}}
.notes{{margin-top:12px;font-size:17px;line-height:1.38;color:{INK2}}}
footer{{margin-top:10px;padding-top:9px;border-top:2px solid {RULE};font-size:15.5px;line-height:1.36;color:{MUTED}}}
footer div:nth-child(2){{color:{INK};font-weight:600}}
"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}{style}</style></head><body><div class="wrap">
<div class="kick" data-el="kicker">{escape(t('B_kicker'))}</div>
<h1 data-el="title">{escape(t('B_title'))}</h1>
<div class="sub" data-el="subtitle">{escape(t('B_subtitle'))}</div>{legend}
<div class="heads"><span></span><span data-el="head_share">{escape(t('B_head_share'))}</span><span></span></div>
<div class="chart">{''.join(rows)}</div>
<div class="notes"><div data-el="note_located">{escape(t('B_note_located'))}</div><div data-el="note_notdrawn">{escape(t('B_note_notdrawn'))}</div></div>
<footer><div data-el="foot_bbcma">{escape(t('B_foot_bbcma'))}</div><div data-el="foot_commit">{escape(t('B_foot_commit'))}</div><div data-el="foot_source">{escape(t('B_foot_source'))}</div></footer>
</div></body></html>"""


def africa_sources():
    s = {'kicker': 'B_kicker', 'title': 'B_title', 'subtitle': 'B_subtitle', 'legend_in': 'B_legend_in', 'legend_out': 'B_legend_out', 'head_share': 'B_head_share',
         'note_located': 'B_note_located', 'note_notdrawn': 'B_note_notdrawn', 'foot_bbcma': 'B_foot_bbcma', 'foot_commit': 'B_foot_commit', 'foot_source': 'B_foot_source'}
    for reg in REGS:
        s.update({f'{reg}_head': f'B_{reg}_head', f'{reg}_share_in': f'B_{reg}_share_in', f'{reg}_lab_in': f'B_{reg}_lab_in', f'{reg}_lab_out': f'B_{reg}_lab_out',
                  f'{reg}_in_usd': f'B_{reg}_in_txt', f'{reg}_out_usd': f'B_{reg}_out_txt'})
        if reg in STORY_REGS:
            s[f'{reg}_where_head'] = 'B_head_where'
            for g in GROUPS[reg]:
                key = f"{reg}_{g.replace(' ', '_')}"
                s[f'{reg}_seg_{g.replace(" ", "_")}'] = f'facts.tsv cell.{reg}.{g}.usd'
                s[f'{key}_lead'] = f'B_{key}_lead'
                s[f'{key}_names'] = ', '.join(f'B_{key}_{j}_org, B_{key}_{j}_usd' for j in range(NNAMES[(reg, g)]))
                for j in range(NNAMES[(reg, g)]):
                    s[f'{key}_{j}_org'] = f'B_{key}_{j}_org'
                    s[f'{key}_{j}_usd'] = f'B_{key}_{j}_usd'
                    s[f'{key}_{j}_extra'] = 'B_mark_not_bbc'
    return s


LAYOUT = """() => {
  const bad = [];
  const W = document.documentElement.clientWidth, H = document.documentElement.clientHeight;
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  const boxes = [];
  for (const e of els) {
    for (const r of e.getClientRects()) {
      if (r.right > W + 0.5 || r.bottom > H + 0.5 || r.left < -0.5 || r.top < -0.5) bad.push('outside canvas: ' + e.dataset.el);
      boxes.push([e, r]);
    }
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, r] = boxes[i], [b, s] = boxes[j];
    if (a === b || a.contains(b) || b.contains(a)) continue;
    const ox = Math.min(r.right, s.right) - Math.max(r.left, s.left), oy = Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top);
    if (ox > 1 && oy > 1) bad.push('overlap: ' + a.dataset.el + ' / ' + b.dataset.el);
  }
  for (const b of document.querySelectorAll('.lb, .rbr, .row, .gl, .seg')) if (b.scrollHeight > b.clientHeight + 1) bad.push('block overflows: ' + (b.textContent || '').trim().slice(0, 40));
  // text must not sit on a flow band: every left label right of the node start, every right label right of the right bars
  return bad;
}"""


def render(name, html, vw, vh, dpr, final_size, sources):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    (out / 'scratch').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=out / 'scratch', prefix='render-', ignore_cleanup_errors=True) as tmp:
        os.environ['TMPDIR'] = os.environ.get('POSTED_TMPDIR') or tmp
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('POSTED_CHROMIUM') or None)
            page = browser.new_page(viewport={'width': vw, 'height': vh}, device_scale_factor=dpr, offline=True)
            page.set_content(html)
            ok = page.evaluate("""async () => { await Promise.all([document.fonts.load('700 40px "Noto Serif"'), document.fonts.load('400 20px "Noto Serif"'),
                 document.fonts.load('400 24px "Inter"'), document.fonts.load('600 24px "Inter"'), document.fonts.load('700 24px "Inter"')]); await document.fonts.ready;
                 return document.fonts.check('700 40px "Noto Serif"') && document.fonts.check('400 20px "Noto Serif"') && document.fonts.check('600 24px "Inter"'); }""")
            if not ok:
                raise SystemExit('FAIL: embedded fonts not applied')
            errors = page.evaluate(LAYOUT)
            els = page.evaluate("() => [...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent])")
            geo = page.evaluate("""() => ({rows: [...document.querySelectorAll('.q')].map(q => Math.round(q.getBoundingClientRect().height / parseFloat(getComputedStyle(q).lineHeight))),
                 marks: [...document.querySelectorAll('[data-mk]')].map(m => [m.dataset.mk, m.dataset.class]),
                 bars: [...document.querySelectorAll('.bar[data-value]')].map(b => [+b.dataset.value, b.getBoundingClientRect().width]),
                 parts: [...document.querySelectorAll('.seg[data-part]')].map(b => [b.dataset.part, +b.dataset.value, b.getBoundingClientRect().width])})""")
            png = page.screenshot(animations='disabled')
            browser.close()
    if errors:
        (out / 'scratch' / f'layout_fail_{name}.png').write_bytes(png)   # kept for looking; never a deliverable
        raise SystemExit('FAIL: layout: ' + '; '.join(errors[:15]) + f' (picture in scratch/layout_fail_{name}.png; quote lines {geo["rows"]})')
    with Image.open(BytesIO(png)) as full:
        full = full.convert('RGB')
        if full.size != final_size:
            full = full.crop((0, 0) + final_size)
        full.save(out / 'figure.png')
        for w in (1200, 560):
            full.resize((w, round(w * full.size[1] / full.size[0])), Image.Resampling.LANCZOS).save(out / f'figure_{w}.png')
        size = full.size
    (out / 'figure.html').write_text(html, encoding='utf-8')
    with open(out / 'elements.tsv', 'w', encoding='utf-8') as f:
        f.write('element\tkind\ttext\trecord_id\n')
        for el, text in els:
            kind = ('kicker' if el == 'kicker' else 'title' if el == 'title' else 'subtitle' if el == 'subtitle' else 'legend' if el.startswith('legend')
                    else 'foot' if el.startswith('foot') else 'note' if el.startswith('note') else 'quotation' if el.endswith('_quote')
                    else 'accent words' if el.endswith('_accent') else 'dollars' if el.endswith(('_usd', '_total', '_inside', '_outside')) else 'organisation'
                    if el.endswith('_org') else 'date' if el.endswith('_date') else 'rank' if el.endswith('_place') else 'label')
            f.write('\t'.join([el, kind, ' '.join(text.split()), sources.get(el, 'NO SOURCE')]) + '\n')
    (out / 'render_geometry.json').write_text(__import__('json').dumps(geo, indent=1), encoding='utf-8')
    print(f'render ok: out/{name}/figure.png {size[0]} x {size[1]}, figure_1200.png, figure_560.png; {len(els)} text elements, none overlapping, none outside; '
          f'quote lines {geo["rows"]}' if geo['rows'] else f'render ok: out/{name}/figure.png {size[0]} x {size[1]}, figure_1200.png, figure_560.png; {len(els)} text elements, none overlapping, none outside')


def main():
    global OUT
    if '--out' not in sys.argv:
        raise SystemExit('usage: build.py --out <folder> [--page-only]')
    OUT = Path(sys.argv[sys.argv.index('--out') + 1])
    which = 'own_words'
    R = read_record()
    html = own_words_html(R) if which == 'own_words' else africa_html(R)
    if '--page-only' in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / 'figure.html').write_text(html, encoding='utf-8')
        print('page written: figure.html (no browser)')
        return
    if which == 'own_words':
        render('own_words', html, 875, 1000, 3, (2625, 3000), OWN_WORDS_SRC)
    else:
        render('africa', html, 1500, 1500, 2, (3000, 3000), africa_sources())


if __name__ == '__main__':
    main()
