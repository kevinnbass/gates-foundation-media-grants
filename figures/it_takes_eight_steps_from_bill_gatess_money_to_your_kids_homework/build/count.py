"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document and counts the grants again out of the foundation's list."""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "It takes eight steps from Bill Gates's money to your kid's homework."
USD, WORDS = 'dollars committed', "purpose in the foundation's words"
LIST = 'gates_committed_grants_updated_20261215.csv'
WHOLE, N, STEPS = 336006812, 265, 72628605
SUMS = [551336, 22984071, 27727295, 9984177, 378000, 1959698, 1500000, 5544028, 2000000]
DEPARTMENTS, AFTER, EARLY = 22177943, 7900010, 6951316  # the eight states alone; the grant of August 2016; before the release of June 2, 2010


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', t.lower())


def check(args):
    S, G, A, Q = [draw_card.table(n) for n in ('the_steps', 'the_grants_of_the_steps', 'all_grants_that_name_the_common_core', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(G), len(A), len(Q)) == (9, 40, N, 24), 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    # the sums, two ways: by the table of steps and by the marks in the whole list
    need([int(r[USD]) for r in S] == SUMS and sum(SUMS) == STEPS, 'a sum of a step')
    for r in S:
        a = [(x['grant number'], x[USD]) for x in G if x['step'] == r['step']]
        b = [(x['grant number'], x[USD]) for x in A if x['step'] == r['step']]
        need(sorted(a) == sorted(b) and len(a) == int(r['grants']) and sum(int(x[1]) for x in a) == int(r[USD]), 'the grants of step '+r['step'])
        own = [x for x in G if x['grant number'] == r['grant they stand in']]
        need(len(own) == 1 and own[0]['step'] == r['step'] and re.search('.*'.join(map(re.escape, r['words on the card'].split(' … '))), own[0][WORDS]), 'the words of step '+r['step'])
        line = f"| {r['step']} | {r['name']} | {r['who']} | {r['grants']} | ${int(r[USD]):,} |"
        need(line in page, 'step on the page: '+r['step'])
        need(f"Step {r['step']}, {r['name']}, {draw_card.short(int(r[USD]))}: {r['who']}, \"{r['words on the card']}\"." in alt, 'step in the description: '+r['step'])
    need(len({r['grant number'] for r in A}) == N and sum(int(r[USD]) for r in A) == WHOLE, 'the whole sum')
    need(sum(int(r[USD]) for r in G if r['receiver'].startswith('Kentucky')) == 10800877 and len({r['receiver'] for r in G if r['step'] == '3'}) == 9, 'Kentucky or the eight states')
    need(sum(int(r[USD]) for r in G if r['step'] == '3' and not r['receiver'].startswith('James B. Hunt')) == DEPARTMENTS, 'the eight departments alone')
    early = [int(r[USD]) for r in G if r['month committed'] < '2010-06']
    need(not [r for r in G if '2010-06' <= r['month committed'] < '2010-09'] and sum(early) == EARLY and f'${EARLY:,}' in page and f'${STEPS-EARLY:,}' in page and f'{100*(STEPS-EARLY)/STEPS:.0f} percent' in page, 'what came before and after the adoptions')
    later = [r for r in A if r['grant number'] == 'OPP1157134']
    need(len(later) == 1 and int(later[0][USD]) == AFTER and later[0]['month committed'] == '2016-08' and draw_card.LATER in later[0][WORDS] and not later[0]['step'] and f'$7.9 million for "{draw_card.LATER}"' in alt, 'the grant of August 2016')
    need(min(r['month committed'] for r in A) == '2008-10' and min(r['month committed'] for r in G) == '2009-10', 'the oldest grants')
    need(f'${WHOLE:,}' in page and f'${STEPS:,}' in page and '$336 million' in alt and '$73 million of the $336 million' in alt, 'the sums on the page')
    known = {int(r[USD]) for r in A} | set(SUMS) | {WHOLE, STEPS, DEPARTMENTS, EARLY, STEPS-EARLY, 10800877, 9961842}
    for name, words in (('the page', page), ('the description', alt), ('the limits', limits)):
        for m in re.findall(r'\$(\d{1,3}(?:,\d{3})+)', words):
            need(int(m.replace(',', '')) in known, name+' has a sum that is in no table: $'+m)
        for m in re.findall(r'\$([\d.]+) million', words):
            need(any(m in (f'{v/1e6:.1f}', f'{v/1e6:.1f}'.removesuffix('.0'), f'{v/1e6:.0f}') for v in known), name+' has a sum that is in no table: $'+m+' million')
    for r in G:
        need(f"| {r['step']} | {r['month committed']} | {r['receiver']} | ${int(r[USD]):,} | {r[WORDS]} |" in page, 'a grant on the page: '+r['grant number'])
    said = [flat(r['the words']) for r in Q]+[flat(r[WORDS]) for r in A]+[flat(r['words on the card']) for r in S]
    for name, words in (('the page', page.split('](CARD.png)', 1)[1]), ('the description', alt), ('the limits', limits)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(all(any(flat(z) in w for w in said) for z in quoted.split(' … ')), name+' quotes what is in no table: '+quoted[:60])
        for bad in ('bought', 'bribe', 'Gates paid', 'Gates wrote the', 'million paid', 'controls', 'coordinated'):
            need(bad not in words, name+' says: '+bad)
    for must in ('every state decided for itself', 'not the same as paid', 'The order of the steps is mine', '$4 billion', 'other goals', 'after most states had adopted', 'exercises'):
        need(must in page and (must in limits), 'a limit is missing: '+must)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat((args.papers/n).read_text(encoding='utf-8')) for n in {r['saved file'] for r in Q}}
        for r in Q:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        need(not any(flat('the foundation apologized to every parent in Kentucky') in x for x in text.values()), 'the control was found')
        lines = (args.papers/LIST).read_text(encoding='utf-8-sig').splitlines(True)
        need('15 December, 2026' in lines[0], 'the day of the list')
        rows = [r for r in csv.DictReader(lines[1:]) if re.search(r'common[ -]core|\bCCSS\b', r['PURPOSE'], re.I)]
        need(sorted((r['GRANT ID'], r['DATE COMMITTED'], r['GRANTEE'], r['AMOUNT COMMITTED'], flat(r['PURPOSE'])) for r in rows) == sorted((r['grant number'], r['month committed'], r['receiver'], r[USD], flat(r[WORDS])) for r in A), 'the grants, counted again')
        # second way: the raw text of the file, no reader of columns
        raw = {m[1]: int(m[3]) for m in re.finditer(r'(?ms)^"?((?:OPP|INV-)[A-Z]*\w+)"?,((?:(?!^"?(?:OPP|INV-)).)*?),\d{4}-\d\d,\d+,(\d+),', ''.join(lines)) if re.search(r'common[ -]core|\bCCSS\b', m[2], re.I)}
        need(all(raw.get(r['grant number']) == int(r[USD]) for r in A), 'the raw lines')
        for r in [x for x in S if (args.papers/f"gates_{x['grant they stand in'].lower()}.txt").is_file()]:
            t = (args.papers/f"gates_{r['grant they stand in'].lower()}.txt").read_text(encoding='utf-8')
            own = next(x for x in A if x['grant number'] == r['grant they stand in'])
            need(f'${int(own[USD]):,}' in t and flat(own[WORDS]) in flat(t), "the foundation's page: "+own['grant number'])
        print(len(Q), 'quotations found,', len(rows), 'grants counted in two ways, the made-up control not found.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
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
