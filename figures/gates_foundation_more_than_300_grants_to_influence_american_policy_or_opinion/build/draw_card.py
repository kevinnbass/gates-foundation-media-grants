"""Draws CARD.png and three previews: five grants in the foundation's own words and all 406 by year."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        lines, y0 = lines+[line], y
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.82, x2+8, y0+size*.25), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    G = {r['grant']: r for r in table('the_406_grants')}
    S = {r['what']: r for r in table('the_sums')}
    word = 'description, word for word'
    n = {k: int(v['grants']) for k, v in S.items()}
    usd = {k: int(v['committed, dollars']) for k, v in S.items()}
    IN = 'counted: policy or opinion in the United States'
    OTHER = 'region served is not America alone'
    ALL = 'the whole list of the foundation'
    need(len(G) == n[IN] == 406, 'the count')
    need(sum(int(r['committed, dollars']) for r in G.values()) == usd[IN], 'the sum')

    a = t(L, 200, "Bill Gates's foundation made more than 300", 152, 700, serif=True)
    b = t(L, 372, 'grants to influence American policy or opinion', 152, 700, RUST, serif=True)
    need(max(a, b) < RR-L, 'title too wide')
    t(L, 482, f"By the foundation's own words for each of the {n[ALL]:,} grants on its list. Five of the 406 we counted:", 74, 500, SEC, width=RR-L)

    y = 540
    five = [('OPP48004', 'The ONE Campaign', 'a group that fights poverty', 'in the presidential election', ''),
            ('OPP1178733', 'New Venture Fund', 'a fund in Washington; ESSA is the federal school law', 'launch effective communications and political strategies', ''),
            ('OPP1148703', 'Entertainment Industry Foundation', "founded by Hollywood legends", 'building a new national narrative about our education system.', ''),
            ('OPP1062620', 'Foundation for Excellence in Education', 'founded by Jeb Bush; Florida gives each school a grade, A to F', 'delivering the message on why there is a drop in school grades,', ''),
            ('OPP1063027', "Colorado Education Association Foundation", "has the name of the teachers' union that fought SB 191, a law on rating teachers", 'create teacher buy-in for SB 191', '')]
    X = 1200
    for i, who, what, mark, _ in five:
        r = G[i]
        d.line((L, y, RR, y), fill=INK if i == 'OPP48004' else RULE, width=4)
        v = int(r['committed, dollars'])
        money = f'${v/1e6:.0f} million' if v > 1e7 else f'${v/1e6:.1f} million' if v >= 1e6 else f'${v:,}'
        t(L, y+118, money, 112, 700, RUST)
        yy = para(L, y+200, who, 62, X-L-60, 650, INK, 1.16, serif=False)
        yy = para(L, yy+6, r['month'][:4]+', '+what, 58, X-L-60, 480, SEC, 1.18, serif=False)
        words = r[word]
        yq = para(X, y+104, '“'+words.rstrip('.')+'.”', 84, RR-X, 480, INK, 1.2, mark=('“' if words.startswith(mark) else '')+mark.rstrip('.')+('.”' if words.rstrip('.').endswith(mark.rstrip('.')) else ''))
        y = max(yy, yq)-20
    d.line((L, y, RR, y), fill=INK, width=4)

    # all grants by year
    y += 104
    K = [r for r in table('the_stricter_reading') if r['reading'] == 'strict']
    need(len(K) == 338, 'the stricter reading')
    t(L, y, f"All 406 we counted, by year: ${usd[IN]/1e6:.0f} million. By a stricter reading, {len(K)}: ${sum(int(r['committed, dollars']) for r in K)/1e6:.0f} million", 74, 700, width=RR-L)
    Y = table('the_years')
    need(sum(int(r['grants']) for r in Y) == 406, 'the years')
    top, base = y+130, y+480
    step = (RR-L)/len(Y)
    big = max(int(r['grants']) for r in Y)
    for k, r in enumerate(Y):
        v, x = int(r['grants']), L+k*step
        h = (base-top)*v/big
        if v:
            d.rectangle((x+8, base-h, x+step-8, base), fill=SAND)
        t(x+step/2, base-h-16, str(v), 60, 600, INK if v else MUTE, 'm')
        t(x+step/2, base+58, "'"+r['year'][2:] if k else r['year'], 56 if k else 50, 480, SEC, 'm')
    d.line((L, base, RR, base), fill=INK, width=3)
    y = base+150
    d.line((L, y-60, RR, y-60), fill=RULE, width=4)
    own = next(r['its words'] for r in table('the_background') if r['key'] == 'own_line')
    need(own.endswith('$49,000,000'), 'the own line')
    foot = [('Its 2025 annual report has a line for “North America Advocacy & Communications”: $49 million.', 700, INK),
            (f'{n[OTHER]} of the 406 aren’t listed for America alone. The ${usd[IN]/1e6:.0f} million is under half a percent of the ${usd[ALL]/1e9:.0f} billion on the list. Committed is not paid. No description uses the word “lobby.”', 500, SEC)]
    y += 34
    for s, w, c in foot:
        y = para(L, y, s, 74, RR-L, w, c, 1.25, serif=False)+8
    y = para(L, y+2, "Sources: Gates Foundation, committed grants, list updated Dec. 15, 2026, and Annual Report 2025. Our count, read by an AI model. SB~191: Chalkbeat and AP, May 2010.", 56, RR-L, 450, MUTE, 1.25, serif=False)
    need(y <= W*1.2, f'too high: {y}')
    return im.crop((0, 0, W, int(y)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
