"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document, reads the tables for Nigeria and for the seven countries again and counts the grants again."""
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
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'In Nigeria, Gates-backed farmers grew more corn. More reported food insecurity.'
USD, IN, OUT = 'dollars committed', 'farmers in the program', 'neighbors'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    F, C, G, S, Z, E = [draw_card.table(n) for n in ('the_fifteen_results_in_nigeria', 'food_in_the_three_countries', 'every_gates_grant_to_agra', 'the_sentences', 'who_lived_in_niger_state', 'the_second_analysis_seven_countries')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(F), len(C), len(G), len(S), len(Z), len(E)) == (15, 3, 34, 36, 4, 12), 'a row is missing')
    R = {int(r['column']): r for r in F}
    need([(R[i][OUT], R[i]['difference'], R[i]['stars']) for i in (1, 4, 9, 13)] == [('0.22', '0.39', '***'), ('0.34', '0.19', '**'), ('2497.9', '346.6', '***'), ('0.50', '0.095', '**')], 'the four results')
    for r in F:
        a, b, d = float(r[IN]), float(r[OUT]), float(r['difference'])
        need(abs(a-b-d) < 1e-6 and abs(100*d/b-float(r['percent difference, computed'])) < .06, 'a sum in the results: '+r['in plain words'])
        need((abs(d/float(r['standard error'])) > 1.8) == bool(r['stars']), 'the stars: '+r['in plain words'])
        p = r['percent printed in the main report, page 39']
        need(not p or abs(100*d/b-float(p[:-1])) < 1.2, 'a printed percent: '+r['in plain words'])
        stars = r['stars'].replace('*', '\\*')
        need(f"| {r['in plain words']} | {r[IN]} | {r[OUT]} | {r['difference']}{stars} | {p or 'not printed'} | {r['farmers counted']} |" in page, 'a result on the page: '+r['in plain words'])
    need((C[2]['neighbors who reported food insecurity'], C[2]['difference']) == (R[13][OUT], R[13]['difference']), 'the three countries')
    need(all(f"| {r['country']} | {r['neighbors who reported food insecurity']} | {r['difference']}" in page for r in C), 'a country on the page')
    share = 'share living in Niger state'
    need([(r['farmers matched'], r[share]) for r in Z] == [('1051', '0.300'), ('1051', '0.272'), ('541', '0.000'), ('541', '0.000')], 'who lived in Niger state')
    need(all(f"| {r['group'][0].upper()+r['group'][1:]} | {r['farmers matched']} | {r[share]} |" in page for r in Z), 'Niger state on the page')
    months = [r for r in E if r['what was measured'].startswith('months')]
    more = 'more than farmers who did not'
    need([r[more] for r in months] == ['1.91', '1.32', '1.56', '1.34'], 'the months of enough food')
    need(all(f"| {r['farmers who'][0].upper()+r['farmers who'][1:]} | {r[more]}\\*\\*\\* |" in page for r in months), 'a month on the page')
    need(all(abs(float(r[more])/float(r['standard error'])) > 2.6 for r in E), 'the stars of the second analysis')
    need('1.91 more months of enough food' in page and '1.91 more months of enough food' in limits, 'the second analysis in words')
    need(all('outside Niger state' in w for w in (page, limits)), 'the corn growers and Niger state')
    late = [r for r in G if r['month committed'] >= '2022-03']
    need(late == [r for r in G if r['after the evaluation was public'] == 'yes'] and len(late) == 12, 'the grants since the evaluation')
    total, after = (sum(int(r[USD]) for r in x) for x in (G, late))
    need((total, after) == (886339673, 216023650) and f'**${after:,}**' in page and f'${total:,}' in page, 'the sums')
    need(all(f"| {r['month committed']} | ${int(r[USD]):,} | {r['purpose']} |" in page for r in late), 'a grant on the page')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE) and len(alt) < 2400, 'headline or ALT')
    head, body = page.split('](CARD.png)', 1)
    need(all(r['the words'] in body for r in S if r['key'] not in ('only_nigeria', 'survey', 'assuming', 'states', 'food_2018_rice', 'region')), 'a passage is wrong below the picture')
    need('**14% more**' in body and '**19% more likely**' in body and 'about 60 in 100, against 50 in 100' in body and 'about 60 in 100, against 50 in 100' in limits, 'the headline numbers')
    pairs = [f'{int(100*float(R[i][IN])+.5)} and {int(100*float(R[i][OUT])+.5)} in 100' for i in (1, 4, 13)]+['2,845 and 2,498 kg a hectare']
    need([R[i]['farmers counted'] for i in (4, 9, 13)] == ['1082', '1068', '2101'] and all('1,082 and 1,068 corn growers' in w and '2,101 farmers' in w for w in (alt, (ROOT/'build/draw_card.py').read_text(encoding='utf-8'))), 'whom the corn and the food numbers cover')
    need(all(x in w for x in pairs for w in (alt, head)) and '19% more likely' in alt and '14% more' in alt and '$216 million' in alt, 'a number in the description')
    said = [flat(r['the words']) for r in S]
    for name, words in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            if quoted in ('Green Revolution', 'Maize', 'Neighbors', 'neighbors', 'Food insecurity', 'food insecurity', 'mixed', 'Experienced food insecurity during the last year'):
                continue
            goal = flat(' '.join(next(r['the words'] for r in S if r['key'] == k) for k in ('goals', 'not_met', 'progress')))
            need(any(flat(quoted) in w for w in said) or flat(quoted) == goal, name+' quotes what is in no table: '+quoted[:60])
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt), ('the card', drawn)):
        for bad in ('19 of 100', 'went hungry', 'same farmers grew', 'Gates paid $', 'in default', 'next door', 'short of food', 'lacked food', 'food shortage', 'farming part worked', '25 million'):
            need(bad not in words.replace('said "More lacked food"', ''), name+' says: '+bad)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace') for n in {r['saved file'] for r in S}}
        for r in S:
            need(flat(r['the words']) in flat(text[r['saved file']]), r['saved file']+': '+r['the words'][:60])
        # the panel for Nigeria: every number of the table, in the order of the printed page
        t = text['piata_final_eval_vol2.txt']
        t = t[t.index('(b) Nigeria'):]
        t = t[:t.index('Standard errors')]
        first, rest = t.split('Observatio', 1)
        first = first[first.index('(15)')+4:]
        need(re.findall(r'\(([\d.]+)\)', first) == [r['standard error'] for r in F], 'the standard errors, read again')
        need(re.findall(r'-?\d+\.\d+', re.sub(r'\([\d.]+\)', '', first)) == [r['difference'] for r in F], 'the differences, read again')
        need(rest.split()[:15] == [r['farmers counted'] for r in F], 'the farmers counted, read again')
        need(rest.split('Comp.')[1].split()[:15] == [r[OUT] for r in F], "the neighbors' values, read again")
        # where the farmers lived, and the second analysis
        two = text['piata_final_eval_vol2.txt']
        need(next(x for x in two.splitlines() if x.startswith('Intra-country regional')).split()[-6:] == [Z[0][share], Z[1][share], '0.028', Z[2][share], Z[3][share], 'N/A'], 'who lived in Niger state, read again')
        need(next(x for x in two.splitlines() if x.startswith('\U0001d475')).split()[-4:] == [r['farmers matched'] for r in Z], 'the matched farmers, read again')
        t = two[two.index('Exhibit E.13: Impacts on farmers who take up', two.index('Exhibit E.13 presents')):]
        t = t[:t.index('Notes:')]
        need(re.findall(r'([\d.]+)\*\*\*', t) == [r[more] for r in E], 'the second analysis, read again')
        need(re.findall(r'\(([\d.]+\.[\d]+)\)', t) == [r['standard error'] for r in E], 'its standard errors, read again')
        seen = t.split('Observations')[1].split()[:12]
        need([seen[4*(k % 3)+k//3] for k in range(12)] == [r['farmers counted'] for r in E], 'its farmers counted, read again')
        # the grants, by the columns and by the raw lines
        lines = (args.papers/'gates_committed_grants_updated_20261215.csv').read_text(encoding='utf-8-sig').splitlines(True)
        rows = [r for r in csv.DictReader(lines[1:]) if r['GRANTEE'] == 'AGRA']
        need(sorted((r['GRANT ID'], r['AMOUNT COMMITTED'], r['DATE COMMITTED']) for r in rows) == sorted((r['grant number'], r[USD], r['month committed']) for r in G), 'the grants, counted again')
        raw = [int(m[1]) for x in lines if re.match(r'"?[A-Z0-9-]+"?,"?AGRA"?,', x) and (m := re.search(r',"?\d{4}-\d\d"?,"?\d*"?,"?(\d+)"?,', x))]
        need(len(raw) == 34 and sum(raw) == total, f'the raw lines: {len(raw)}')
        print(len(S), 'quotations found in their documents, 15 results for Nigeria and 12 for the seven countries read again, 34 grants counted in two ways.')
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
