"""Check the tables, the page, the card and all pixels. --papers FOLDER reads the foundation's whole list again and looks up every grant and passage."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
import counting
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Bill Gates's foundation made more than 300 grants to influence American policy or opinion"
USD, WORD, KIND = 'committed, dollars', 'description, word for word', 'what the description names'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    G, A, Y, S, C, B, E = [draw_card.table(n) for n in ('the_406_grants', 'left_out_and_told_apart', 'the_years', 'the_sums', 'the_check', 'the_background', 'the_edge')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    n = {r['what']: (int(r['grants']), int(r[USD])) for r in S}
    total = lambda rows: (len(rows), sum(int(r[USD]) for r in rows))
    need(len({r['grant'] for r in G+A}) == len(G)+len(A), 'a grant stands twice')
    need(total(G) == (406, 509418175) == n['counted: policy or opinion in the United States'], 'the count or the sum')
    K = draw_card.table('the_stricter_reading')
    strict = [r for r in K if r['reading'] == 'strict']
    need(sorted((r['grant'], r[USD]) for r in K) == sorted((r['grant'], r[USD]) for r in G) and total(strict) == (338, 450069548), 'the stricter reading')
    home = [r for r in strict if {g['grant']: g for g in G}[r['grant']]['region served, by the list'] == 'AMERICA']
    need(total(home) == (302, 291478095) and all(x in page for x in ('$450,069,548', '$291,478,095')), 'the stricter reading, America alone')
    kinds = {'policy': 'names laws, policy, budgets or the people who make them', 'opinion': 'names what the public or a group of it thinks, knows or supports', 'both': 'names both'}
    for k, s in kinds.items():
        need(total([r for r in G if r[KIND] == k]) == n[s], 'the kinds do not add up: '+k)
    aid = [r for r in G if re.search(counting.FOREIGN, r[WORD], re.I)]
    need(total(aid) == n['names foreign aid, foreign assistance or development assistance'], 'foreign aid')
    need(total([r for r in G if r not in aid and re.search(counting.SCHOOL, r[WORD], re.I)]) == n['names schools, students, teachers, colleges or education, by word, and not foreign aid'], 'schools')
    where = lambda r: r['region served, by the list'].split(', ')
    alone, mixed, unnamed = [r for r in G if where(r) == ['AMERICA']], [r for r in G if 'AMERICA' in where(r) and len(where(r)) > 1], [r for r in G if 'AMERICA' not in where(r)]
    for rows, s in ((alone, 'region served by the list is America alone'), (mixed+unnamed, 'region served is not America alone'), (mixed, 'of these, the list names America and other places'), (unnamed, 'of these, the list does not name America, but the description names the U.S.')):
        need(total(rows) == n[s], 'the regions: '+s)
    need(all(re.search(r'\bU\.?S\.?\b|United States|America', r[WORD]) for r in unnamed), 'a grant without America')
    need(sum('implement' in r[WORD].lower() for r in G) == 32, 'the word implement')
    counted = {r['grant']: r for r in G}
    for r in E:
        need((r['grant'] in counted) == (r['counted'] == 'in'), 'the edge: '+r['grant'])
        need(r['page of the grant'] in page, 'the edge on the page: '+r['grant'])
    need(total([r for r in A if r[KIND].startswith('advocacy')]) == n['told apart: names advocacy, but no law, policy or opinion'], 'told apart')
    for r in Y:
        need((int(r['grants']), int(r[USD])) == total([g for g in G if g['month'][:4] == r['year']]), 'the year '+r['year'])
        need(f"| {r['year']} | {r['grants']} | ${int(r[USD]):,} |" in page, 'a year on the page')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for r in G:
        need(f"| [{r['month']}]({r['page of the grant']}) | {r['who gets it']} | ${int(r[USD]):,} | {r[KIND]} | {r[WORD].replace('|', '/')} |" in page, 'a grant on the page: '+r['grant'])
    said = ' '.join(flat(r[WORD]) for r in G+A+E)+' '.join(flat(r['its words']) for r in B)
    known = {int(r[USD]) for r in G+A+Y+S+E} | {49000000, 450069548, 291478095}
    plain = page.split('## All 406 grants')[0]
    for name, words in (('the page', plain), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(flat(quoted) in said or quoted.strip('.') == 'lobby', name+' quotes what is in no table: '+quoted[:60])
        for x in re.findall(r'\$(\d{1,3}(?:,\d{3})*)(?!,?\d|\.\d| million| billion)', words):
            need(int(x.replace(',', '')) in known, name+' has a sum that is in no table: $'+x)
        need(not re.search(r'\b(bought|bribed|illegal|lied|hid|paid out)\b', words, re.I), name+' says too much')
    for x in ('**Committed is not paid.**', 'less than half a percent', '"lobby"', '366 of the 406', 'Another reader would move some', 'outside the United States', 'an AI model', 'of a "non-partisan campaign" that', 'listed twice', '133', 'about four'):
        need(x in plain, 'a limit is missing: '+x)
    for r in C:
        need(f"| {r['step']} | {int(r['grants']):,} |" in plain, 'a step of the check')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        rows = counting.grants(args.papers)
        by = {r['GRANT ID']: r for r in rows}
        need(len(rows) == len(by) == n['the whole list of the foundation'][0] and sum(r['dollars'] for r in rows) == n['the whole list of the foundation'][1], 'the whole list')
        for g in G+A+E:
            r = by[g['grant']]
            need((g['month'], g['who gets it'], int(g[USD]), g[WORD], g['page of the grant']) == (r['DATE COMMITTED'], r['GRANTEE'], r['dollars'], r['words'], r['page']), 'not as on the list: '+g['grant'])
        need(not any('lobby' in r['words'].lower() for r in rows), 'lobby')
        bare = lambda f: flat(re.sub(r'(?s)<(script|style).*?</\1>|<[^>]+>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace')))
        for r in B:
            need(flat(r['its words']) in bare(r['saved file']), r['key'])
        pages = sorted(args.papers.glob('gates_grant_*.html'))
        for p in pages:
            g = by[p.stem.replace('gates_grant_', '').upper()]
            t = bare(p.name)
            need(flat(g['words']) in t and flat(f"{g['dollars']:,}") in t, p.name)
        need({'OPP48004', 'OPP1148703', 'OPP1178733', 'OPP1062620', 'OPP1063027'} <= {p.stem.replace('gates_grant_', '').upper() for p in pages}, 'the page of a grant on the card')
        print(f'{len(rows):,} grants read; {len(G)} counted ones and {len(A)} others as on the list; {len(pages)} pages of single grants and {len(B)} passages found.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for f, im in draw_card.pictures():
        with Image.open(ROOT/f) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+f)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, f = line.split('  ', 1)
        need(digest(ROOT/f) == a, f)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
