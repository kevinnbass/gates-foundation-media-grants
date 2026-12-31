"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document, every box in the manual, and counts the grants again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Gates's foundation committed $106 million to a database for children's records"
USD, PURPOSE = 'dollars committed', "purpose in the foundation's words"


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    G, B, M, E, S = [draw_card.table(n) for n in ('the_two_grants', 'the_boxes', 'the_limits_of_the_contract', 'the_days', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    need((len(G), len(B), len(M), len(E), len(S)) == (2, 14, 3, 5, 55), 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    head, body = page.split('](CARD.png)', 1)
    total = sum(int(r[USD]) for r in G)
    need(total == 106027523 and f'**${total:,}**' in body, 'the sum of the grants')
    need(all(f"| {r['month committed']} | {r['grantee']} | ${int(r[USD]):,} | [{r[PURPOSE]}]" in body for r in G), 'a grant on the page')
    need(all(f"| {r['what it is about']} | {r['words of the manual']} | {r['list in the manual']} | {r['page']} |" in body for r in B), 'a box on the page')
    need(int(G[1][USD]) == 18694189 and 'wind down' in G[1][PURPOSE] and 'The second one, $18,694,189, is described as money for closing it down.' in body , 'the grant for closing down')
    need('student data, including names, only from' in body and "held students' names" in limits and not any(re.search(r"No document I have|names of New York.s children (went in|did)|haven't seen", w, re.I) for w in (page, limits, alt, drawn)), 'the names that went in for a test')
    need([(r['key'], int(r['dollars'])) for r in M] == [('privacy', 1000000), ('most_else', 100000), ('insurance', 2500000)], 'the limits of the contract')
    need(all(f"| ${int(r['dollars']):,} | {r['what it covers']} |" in body for r in M), 'a limit on the page')
    need(round(100*1000000/2700000) == 37 and '37 cents' in body and '37 cents' in alt, '37 cents')
    days = [date.fromisoformat(r['day']) for r in E]
    need([(d-days[2]).days for d in days] == [int(r['days since the ruling']) for r in E] and (days[3]-days[2]).days == 54 and '**54 days**' in body, 'the days')
    need(all(f"| {r['day']} | [{r['what happened']}]" in body for r in E), 'a day on the page')
    need(all(r['the words'].rstrip('.').replace('"', "'") in body.replace('"', "'") for r in S if r['key'] not in ('cap_privacy', 'domains', 'cap_else', 'students', 'policy', 'closing')), 'a passage is wrong below the picture')
    crops = [r for r in B if r['cut-out'].startswith('manual_page')]
    need(len(crops) == 9 and all((ROOT/'build/crops'/(r['cut-out']+'.png')).is_file() and r['cut-out'] in drawn for r in crops), 'a cut-out')
    need(all(r['words of the manual'] in alt and r['words of the manual'] in head for r in crops), 'a box in the description')
    need(all(x in w for x in ('$106 million', '$1 million', '$18.7 million') for w in (alt, head)) and "New York's 2.7 million students: 37 cents" in alt and '2.7 million students: 37 cents' in drawn and '54 days later' in alt, 'a number in the description')
    said = [flat(r['the words']) for r in S]+[flat(r['words of the manual']) for r in B]+[flat(r[PURPOSE]) for r in G]
    for name, words in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(quoted == 'box' or any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for name, words in (('the page', page), ('the limits', limits.split('\n', 4)[4]), ('the description', alt), ('the card', drawn)):
        for bad in ('stole', 'leaked', 'was sold', 'Gates paid', 'Social Security', '106 million paid'):
            need(bad not in words, name+' says: '+bad)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}
        for n in {r['saved file'] for r in S}:
            t = (args.papers/n).read_text(encoding='utf-8-sig', errors='replace')
            text[n] = flat(re.sub(r'(?m)^\s*\d{1,2} ', '', t) if n.startswith('ny_law') else t)
        for r in S:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        need(not any(flat('the foundation apologized to every parent in Albany') in t for t in text.values()), 'the control was found')
        # every box: the form feeds of the saved text give the page, the last heading above it gives the list
        pages = (args.papers/'full_data_elements.txt').read_text(encoding='utf-8').split('\f')
        for r in B:
            n = int(r['page'])
            hit = re.search(r'•\s+'+re.escape(r['words of the manual'])+r'\s*$', pages[n-1], re.M)
            need(hit, 'no such box on page '+r['page']+': '+r['words of the manual'])
            above = '\n'.join(pages[:n-1])+'\n'+pages[n-1][:hit.start()]
            need(re.findall(r'^\s*(\w+Type)\s*$', above, re.M)[-1] == r['list in the manual'], 'another list: '+r['words of the manual'])
        # the grants, by the columns and by the raw lines, and on the two pages of the foundation
        lines = (args.papers/'gates_committed_grants_updated_20261215.csv').read_text(encoding='utf-8-sig').splitlines(True)
        rows = [r for r in csv.DictReader(lines[1:]) if re.match(r'in\s?bloom\b|shared learning collab', r['GRANTEE'], re.I)]
        need(sorted((r['GRANT ID'], r['AMOUNT COMMITTED'], r['DATE COMMITTED'], r['PURPOSE']) for r in rows) == sorted((r['grant number'], r[USD], r['month committed'], r[PURPOSE]) for r in G), 'the grants, counted again')
        raw = [int(re.search(r',\d{4}-\d\d,\d+,(\d+),', x)[1]) for x in lines if re.match(r'\w+-?\w*,"?(inBloom|Shared Learning Collab)', x)]
        need(len(raw) == 2 and sum(raw) == total, 'the raw lines')
        for r in G:
            t = (args.papers/f"gates_grant_{r['grant number']}.txt").read_text(encoding='utf-8')
            need(f'${int(r[USD]):,}' in t and flat(r[PURPOSE]) in flat(t), "the foundation's page: "+r['grant number'])
        print(len(S), 'quotations found,', len(B), 'boxes found on their pages, 2 grants counted in three ways, the made-up control not found.')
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
