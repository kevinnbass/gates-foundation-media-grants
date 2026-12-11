#!/usr/bin/env python3
"""The check of this folder: fourteen tests, each with one or more planted faults that its own test must refuse. Reads only this folder.
Usage: python3 -I -B build/check.py   (writes nothing). The last line is ENTRY CHECK: PASS or ENTRY CHECK: FAIL."""
import copy, hashlib, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_tsv, usd, years, LABELS, BAND_ON_CARD

TEXT_FILES = ['LIMITS.md', 'CHECKS.md', 'REPRODUCE.md', 'claims.tsv', 'elements.tsv', 'record.tsv', 'sources.tsv',
              'build/strings.tsv', 'build/common.py', 'build/build.py', 'build/make_record.py', 'build/reproduce.py']
STRINGS_SHA256 = '032149a10648992f7e6e5b69a71d54430628579a061fbc6117722420100dd5d8'
PAYMENT = re.compile(r'\b(paid|pays|payola|bought|payment)\b', re.I)
FOOT1_PHRASE = 'Commitments are promises that can be paid over years, not payments.'
RANKING = re.compile(r'\b(top|largest|biggest|highest|leading|most|best|first place|number one)\b', re.I)
PRONOUN = re.compile(r'\b(he|she|him|her|his|hers|himself|herself)\b', re.I)
CHOOSER = re.compile(r'\bthe (owner|author)\b', re.I)
MOTIVE = re.compile(r'\b(PR|public relations|positive press|promote|propaganda|in return|in exchange|influence)\b', re.I)


def load():
    D = {'files': {}, 'bytes': {}}
    for p in sorted(ROOT.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            rel = p.relative_to(ROOT).as_posix()
            D['bytes'][rel] = p.read_bytes()
    for f in TEXT_FILES + ['quotes.tsv', 'MANIFEST.tsv', 'MANIFEST.sha256']:
        D['files'][f] = D['bytes'].get(f, b'').decode('utf-8')
    D['record'] = read_tsv(ROOT / 'record.tsv')
    D['V'] = {r['id']: r['value'] for r in D['record']}
    D['elements'] = read_tsv(ROOT / 'elements.tsv')
    D['render'] = read_tsv(ROOT / 'render_log.tsv')
    D['strings'] = {r['key']: r['string'] for r in read_tsv(ROOT / 'build' / 'strings.tsv')}
    D['grants'] = read_tsv(ROOT / 'record' / 'grants_of_the_19.tsv')
    D['band'] = {r['grant_id']: r for r in read_tsv(ROOT / 'record' / 'band_lines.tsv')}
    D['orgs'] = read_tsv(ROOT / 'record' / 'organisations.tsv')
    D['quotes'] = read_tsv(ROOT / 'quotes.tsv')
    D['claims'] = read_tsv(ROOT / 'claims.tsv')
    return D


def unquote(s):
    """The text outside straight double quotation marks."""
    return re.sub(r'"[^"]*"', ' ', s)


def t_manifest(D):
    bad = []
    man = {r.split('\t')[0]: r.split('\t')[1] for r in D['files']['MANIFEST.tsv'].splitlines()[1:] if r}
    listed = set(man)
    real = set(D['bytes']) - {'MANIFEST.tsv', 'MANIFEST.sha256'}
    if listed != real:
        bad.append(f'MANIFEST.tsv lists {sorted(listed ^ real)} wrongly')
    for f, h in man.items():
        if f in D['bytes'] and hashlib.sha256(D['bytes'][f]).hexdigest() != h:
            bad.append(f'{f}: sha256 differs from MANIFEST.tsv')
    sums = {ln[66:]: ln[:64] for ln in D['files']['MANIFEST.sha256'].splitlines() if ln}
    if set(sums) != real or any(hashlib.sha256(D['bytes'][f]).hexdigest() != h for f, h in sums.items() if f in D['bytes']):
        bad.append('MANIFEST.sha256 does not match the files')
    return bad


def t_record_sources(D):
    bad = []
    for r in D['record']:
        if not r['read_from'].strip() or not r['read_from_sha256'].strip():
            bad.append(f"{r['id']}: an empty read_from cell")
            continue
        for f, h in zip(r['read_from'].split(' ; '), r['read_from_sha256'].split(' ; ')):
            if f in D['bytes'] and hashlib.sha256(D['bytes'][f]).hexdigest() != h.split(' ')[0]:
                bad.append(f"{r['id']}: {f} differs from its read_from_sha256")
    for g in D['grants']:
        if not g['read_from_sha256'].strip():
            bad.append(f"{g['grant_id']}: an empty read_from_sha256")
    return bad


def t_recount(D):
    """Every figure of a row recounted from the grants table, and the totals from organisations.tsv."""
    bad = []
    V = D['V']
    for k in range(1, int(V['ROWS']) + 1):
        rid = f'R{k:02d}'
        gs = [g for g in D['grants'] if g['row_label'] == V[rid + '.LABEL']]
        yrs = [int(g['date'][:4]) for g in gs]
        got = (str(sum(int(g['amount_usd']) for g in gs)), str(len(gs)), str(min(yrs)), str(max(yrs)))
        if got != (V[rid + '.TOTAL'], V[rid + '.GRANTS'], V[rid + '.FIRST'], V[rid + '.LAST']):
            bad.append(f'{rid}: record {V[rid + ".TOTAL"]} recount {got}')
    if str(sum(int(g['amount_usd']) for g in D['grants'])) != V['TOTAL_19'] or str(len(D['grants'])) != V['GRANTS_19']:
        bad.append('the total of the 19 differs from the grants table')
    if sum(int(V[f'R{k:02d}.TOTAL']) for k in range(1, int(V['ROWS']) + 1)) != int(V['TOTAL_19']):
        bad.append('the total of the 19 is not the sum of its rows')
    news = [o for o in D['orgs'] if o['category'] == 'News outlet']
    if (str(len(news)), str(sum(int(o['total_usd']) for o in news))) != (V['NEWS_N'], V['NEWS_TOTAL']):
        bad.append('the news outlets differ from organisations.tsv')
    if V['ROWS'] != '19' or len({g['row_label'] for g in D['grants']}) != 19:
        bad.append('not 19 rows')
    return bad


def t_strings(D):
    bad = []
    if hashlib.sha256(D['bytes']['build/strings.tsv']).hexdigest() != STRINGS_SHA256:
        bad.append('build/strings.tsv is not the file of the fixed strings')
    E = {e['element_id']: e['text'] for e in D['elements']}
    for eid, key in [('S.total', 'gn3_big_number'), ('S.headline', 'gn3_headline'), ('S.sub', 'gn3_sub'), ('S.foot1', 'gn1_foot1'), ('S.foot2', 'gn1_foot2'), ('S.foot3', 'gn1_foot3')]:
        if E.get(eid) != D['strings'][key]:
            bad.append(f'{eid} is not the fixed string {key}')
    foot = [e for e in D['elements'] if e['kind'] == 'foot']
    if len(foot) != 3:
        bad.append(f'the foot holds {len(foot)} lines, not 3')
    return bad


def t_rows(D):
    """The rows: labels, sums and notes as the record holds them, in order of the sum; the BBC row holds the BBC's own grants;
    no total adds a name outside the 19."""
    bad = []
    V = D['V']
    E = {e['element_id']: e['text'] for e in D['elements']}
    prev = None
    for k in range(1, int(V['ROWS']) + 1):
        rid = f'R{k:02d}'
        t = int(V[rid + '.TOTAL'])
        want = (V[rid + '.LABEL'], usd(t), years(V[rid + '.FIRST'], V[rid + '.LAST'], V[rid + '.GRANTS']), str(t))
        if (E.get(rid + '.label'), E.get(rid + '.sum'), E.get(rid + '.note'), E.get(rid + '.bar')) != want:
            bad.append(f'{rid}: drawn {E.get(rid + ".label")} {E.get(rid + ".sum")} {E.get(rid + ".note")}')
        if prev is not None and t >= prev:
            bad.append(f'{rid}: not in order of the sum')
        prev = t
        if re.match(r'^\s*(#|\d)', E.get(rid + '.label', '')):
            bad.append(f'{rid}: a rank number before the label')
    labels = [V[f'R{k:02d}.LABEL'] for k in range(1, int(V['ROWS']) + 1)]
    if sorted(labels) != sorted(LABELS.values()):
        bad.append('the row labels are not the 19 labels')
    bbc = [g for g in D['grants'] if g['row_label'] == 'BBC']
    if {g['grantee_as_listed'] for g in bbc} != {'British Broadcasting Corporation'}:
        bad.append('the BBC row holds a grantee other than the British Broadcasting Corporation')
    bk = [f'R{k:02d}' for k in range(1, 20) if V.get(f'R{k:02d}.LABEL') == 'BBC']
    if bk and E.get(bk[0] + '.sum') != usd(sum(int(g['amount_usd']) for g in bbc)):
        bad.append('the BBC row does not print the BBC\'s own sum')
    tot = usd(sum(int(V[f'R{k:02d}.TOTAL']) for k in range(1, int(V['ROWS']) + 1)))
    for eid in ('S.total', 'S.foot2'):
        amounts = re.findall(r'\$[\d,]*\d', E.get(eid, ''))
        if tot not in amounts:
            bad.append(f'{eid} does not hold the sum of the 19 rows ({tot})')
    for a in re.findall(r'\$[\d,]*\d', E.get('S.total', '') + ' ' + E.get('S.sub', '') + ' ' + E.get('S.headline', '')):
        if a != tot:
            bad.append(f'the top of the card holds a total {a} that is not the sum of the 19 rows')
    return bad


def t_no_line(D):
    """No purpose line anywhere on the card: no quotation mark in any string drawn or listed, no run of six words of any of the
    73 purpose lines, no element of the kind purpose line, no band."""
    bad = []
    QM = re.compile('["\u201c\u201d\u2018\u2019\u00ab\u00bb]')
    def words(t):
        return re.findall(r"[a-z0-9]+", t.lower())
    runs = set()
    for g in D['grants']:
        w = words(g['purpose'])
        runs |= {' '.join(w[i:i + 6]) for i in range(len(w) - 5)}
    drawn = [(e['element_id'], e['text']) for e in D['elements']] + [(r['element_id'], r['text']) for r in D['render'] if r['kind'] == 'text']
    for eid, t in drawn:
        if QM.search(t):
            bad.append(f'{eid}: a quotation mark on the card')
        w = words(t)
        if any(' '.join(w[i:i + 6]) in runs for i in range(len(w) - 5)):
            bad.append(f'{eid}: six words of a purpose line on the card')
    if any(e['kind'] == 'purpose line' or re.match(r'^B\d+\.', e['element_id']) for e in D['elements']):
        bad.append('an element of a top band or a purpose line')
    if any(r['kind'] == 'panel' or r['element_id'].startswith(('S.band', 'B')) for r in D['render']):
        bad.append('a band drawn on the card')
    if BAND_ON_CARD or any(r['id'].startswith('B') and r['id'][1:2].isdigit() for r in D['record']):
        bad.append('the build names a grant for the top of the card')
    return bad


def t_total(D):
    """The one large number: the sum of the 19 rows, recounted from the grants table, at the top of the card and in the largest type
    of the card, at least twice the size of any other text."""
    bad = []
    tot = usd(sum(int(g['amount_usd']) for g in D['grants']))
    e = [x for x in D['elements'] if x['element_id'] == 'S.total']
    r = [x for x in D['render'] if x['element_id'] == 'S.total']
    if len(e) != 1 or len(r) != 1:
        return ['the large number is not drawn once']
    if e[0]['text'] != tot or r[0]['text'] != tot or D['V']['TOTAL_19'] != tot.replace('$', '').replace(',', '') or D['strings'].get('gn3_big_number') != tot:
        bad.append(f"the large number {e[0]['text']} / {r[0]['text']} is not the sum of the 19 rows {tot}")
    others = [int(x['font_size']) for x in D['render'] if x['kind'] == 'text' and x['element_id'] != 'S.total']
    if int(r[0]['font_size']) < 2 * max(others):
        bad.append(f"the large number ({r[0]['font_size']} px) is not twice the largest other type ({max(others)} px)")
    if int(r[0]['y0']) > min(int(x['y0']) for x in D['render'] if x['kind'] == 'text'):
        bad.append('the large number is not at the top of the card')
    return bad


def t_quotes(D):
    bad = []
    q = {r['grant_id']: r['quotation'] for r in D['quotes'] if r['grant_id'].strip()}
    for g in D['grants']:
        if q.get(g['grant_id']) != g['purpose']:
            bad.append(f"{g['grant_id']}: quotes.tsv does not hold the purpose line whole")
    if len(D['grants']) != 73:
        bad.append(f'{len(D["grants"])} grants, not 73')
    return bad


def t_card_words(D):
    """On the card: no word of payment (but the fixed foot's own sentence), no ranking word or superlative, no motive word."""
    bad = []
    for e in D['elements']:
        s = e['text'].replace(FOOT1_PHRASE, ' ')
        if PAYMENT.search(s):
            bad.append(f"{e['element_id']}: a word that says money moved")
        if RANKING.search(s):
            bad.append(f"{e['element_id']}: a ranking word or superlative")
        if e['kind'] != 'purpose line' and MOTIVE.search(unquote(s)):
            bad.append(f"{e['element_id']}: a word of motive outside the quotation")
    return bad


def t_folder_words(D):
    """In every text of this folder (quotations of quotes.tsv and quoted words aside): no pronoun for a person, no word for who
    chose the names that means a person, no motive word, no word of payment (but the fixed foot's sentence)."""
    bad = []
    for f in TEXT_FILES:
        if f == 'build/check.py':
            continue
        s = D['files'][f]
        for g in D['grants']:
            s = s.replace(g['purpose'], ' ')
        for b in D['band'].values():
            s = s.replace(b['cut_that_passes'], ' ') if b['cut_that_passes'] else s
        s = unquote(s).replace(FOOT1_PHRASE, ' ')
        s = re.sub(r"'[^'\n]{12,}'", ' ', s)
        for name, rx in (('a pronoun for a person', PRONOUN), ('a word for a person who chose', CHOOSER), ('a word of motive', MOTIVE),
                         ('a word that says money moved', PAYMENT)):
            if rx.search(s):
                bad.append(f'{f}: {name} ({rx.search(s).group(0)})')
    return bad


def t_claims(D):
    bad = []
    for c in D['claims']:
        s = c['sentence'].replace('\\n', '\n')
        if len(s) > 280:
            bad.append(f"claim {c['n']}: {len(s)} characters")
        if PAYMENT.search(s) or 'committed' not in s:
            bad.append(f"claim {c['n']}: a word that says money moved, or no 'committed'")
        if s.replace('\n', '\\n') != D['strings'].get(c['string_key']):
            bad.append(f"claim {c['n']}: not the fixed string")
    return bad


def t_layout(D):
    bad = []
    boxes = [(r['element_id'], int(r['x0']), int(r['y0']), int(r['x1']), int(r['y1'])) for r in D['render'] if r['kind'] in ('text', 'bar')]
    for e, x0, y0, x1, y1 in boxes:
        if x0 < 0 or y0 < 0 or x1 > 3000 or y1 > 3000:
            bad.append(f'{e}: outside the page')
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                bad.append(f'{a[0]} overlaps {b[0]}')
    return bad


def t_colour(D):
    bad = []
    for r in D['render']:
        h = r['fill'].lstrip('#')
        if len(h) == 6:
            R, G, B = (int(h[i:i + 2], 16) for i in (0, 2, 4))
            if R > 150 and R > G + 60 and R > B + 60:
                bad.append(f"{r['element_id']}: a red fill {r['fill']}")
    if len({r['fill'] for r in D['render'] if r['kind'] == 'bar'}) != 1:
        bad.append('the bars are not one colour')
    return bad


def t_dollar_sizes(D):
    """No dollar figure drawn larger than a row's sum, but the one large number; the large number directly over the headline."""
    bad = []
    sums = [int(r['font_size']) for r in D['render'] if re.match(r'^R\d\d\.sum$', r['element_id'])]
    if not sums:
        return ['no row sum is drawn']
    for r in D['render']:
        if r['kind'] == 'text' and r['element_id'] != 'S.total' and '$' in r['text'] and int(r['font_size']) > min(sums):
            bad.append(f"{r['element_id']}: a dollar figure drawn at {r['font_size']} px, larger than a row's sum ({min(sums)} px)")
    t = [r for r in D['render'] if r['element_id'] == 'S.total']
    h = [r for r in D['render'] if r['element_id'] == 'S.headline']
    if len(t) != 1 or len(h) != 1:
        return bad + ['the large number or the headline is not drawn once']
    between = [r for r in D['render'] if r['element_id'] not in ('S.total', 'S.headline') and int(r['y1']) > int(t[0]['y1']) - 1 and int(r['y0']) < int(h[0]['y0'])]
    if between or int(h[0]['y0']) - int(t[0]['y1']) > 40:
        bad.append('the large number does not stand directly over the headline')
    return bad


def el(D, eid):
    return [e for e in D['elements'] if e['element_id'] == eid][0]


def p_file_changed(D): D['bytes']['LIMITS.md'] = D['bytes']['LIMITS.md'] + b' '
def p_empty_sha256(D): D['record'][0]['read_from_sha256'] = ''
def p_sum_off_by_one(D): D['V']['R01.TOTAL'] = str(int(D['V']['R01.TOTAL']) + 1)
def p_string_reworded(D): el(D, 'S.headline')['text'] = el(D, 'S.headline')['text'].replace('19 well-known', 'the well-known')
def p_rank_number(D): el(D, 'R01.label')['text'] = '1. ' + el(D, 'R01.label')['text']
def p_other_body_in_bbc_row(D):
    k = [e for e in D['elements'] if e['text'] == 'BBC'][0]['element_id'][:3]
    el(D, k + '.sum')['text'] = usd(3668657 + 64067645)
def p_total_beyond_the_rows(D):
    el(D, 'S.total')['text'] = usd(int(D['V']['TOTAL_19']) + 7653467)
def p_quotation_mark_drawn(D):
    x = [r for r in D['render'] if r['element_id'] == 'S.sub'][0]; x['text'] = x['text'] + ' "Committed."'
def p_purpose_line_drawn(D):
    g = [g for g in D['grants'] if g['grant_id'] == 'INV-055778'][0]
    D['render'].append({'element_id': 'S.note', 'kind': 'text', 'text': g['purpose'], 'x0': '130', 'y0': '2950', 'x1': '200', 'y1': '2990', 'font_size': '30', 'fill': '#161616', 'detail': 'lines=1'})
def p_purpose_line_listed(D):
    D['elements'].append({'element_id': 'B1.quote', 'kind': 'purpose line', 'text': 'to support the National Education Summit', 'rests_on': 'B1.TEXT', 'emphasis': '-'})
def p_band_drawn(D):
    D['render'].append({'element_id': 'S.band', 'kind': 'panel', 'text': '-', 'x0': '100', 'y0': '760', 'x1': '2900', 'y1': '770', 'font_size': '0', 'fill': '#EEEBE4', 'detail': 'the top band'})
def p_large_number_off(D):
    t = int(D['V']['TOTAL_19']) + 1
    el(D, 'S.total')['text'] = usd(t); [r for r in D['render'] if r['element_id'] == 'S.total'][0]['text'] = usd(t)
def p_large_number_drawn_other(D): [r for r in D['render'] if r['element_id'] == 'S.total'][0]['text'] = usd(int(D['V']['TOTAL_19']) - 1000)
def p_large_number_small(D): [r for r in D['render'] if r['element_id'] == 'S.total'][0]['font_size'] = '96'
def p_dollar_figure_larger(D): [r for r in D['render'] if r['element_id'] == 'S.foot2'][0]['font_size'] = '90'
def p_line_between_number_and_headline(D):
    t = [r for r in D['render'] if r['element_id'] == 'S.total'][0]
    D['render'].append({'element_id': 'S.between', 'kind': 'text', 'text': 'committed', 'x0': '130', 'y0': str(int(t['y1'])), 'x1': '300', 'y1': str(int(t['y1']) + 2), 'font_size': '2', 'fill': '#161616', 'detail': 'lines=1'})
def p_large_number_low(D): [r for r in D['render'] if r['element_id'] == 'S.total'][0]['y0'] = '900'
def p_line_missing(D): D['quotes'] = D['quotes'][1:]
def p_money_moved_word(D): el(D, 'S.foot3')['text'] += ' Paid by the foundation.'
def p_ranking_word(D): el(D, 'S.headline')['text'] = 'The top outlets'
def p_superlative(D): el(D, 'S.sub')['text'] += ' The largest sums.'
def p_motive_word_outside_quotation(D): el(D, 'S.foot3')['text'] += ' A grant for influence.'
def p_motive_abbreviation(D): el(D, 'S.foot3')['text'] += ' A PR budget.'
def p_pronoun_for_person(D): D['files']['LIMITS.md'] += '\nThe chair said his view.\n'
def p_person_as_chooser(D): D['files']['LIMITS.md'] += '\nThe names were chosen by the author.\n'
def p_claim_without_committed(D): D['claims'][0]['sentence'] = D['claims'][0]['sentence'].replace('committed', 'paid')
def p_overlap(D):
    r = [x for x in D['render'] if x['element_id'] == 'R02.label'][0]
    r['y0'] = str(int(r['y0']) - 60)
def p_red_fill(D): [x for x in D['render'] if x['kind'] == 'bar'][0]['fill'] = '#D62728'


TESTS = [('T01 manifests list every file but themselves, with its sha256', t_manifest, [p_file_changed]),
         ('T02 every record row names its file and sha256', t_record_sources, [p_empty_sha256]),
         ('T03 every figure recounted from the grants table and organisations.tsv', t_recount, [p_sum_off_by_one]),
         ('T04 the fixed strings stand word for word; three foot lines', t_strings, [p_string_reworded]),
         ('T05 the rows: as the record, in order of the sum, no rank number, the BBC row the BBC alone, no total beyond the 19', t_rows,
          [p_rank_number, p_other_body_in_bbc_row, p_total_beyond_the_rows]),
         ('T06 no purpose line on the card: no quotation mark, no six words of any of the 73 lines, no band', t_no_line, [p_quotation_mark_drawn, p_purpose_line_drawn, p_purpose_line_listed, p_band_drawn]),
         ('T07 quotes.tsv holds all 73 purpose lines whole', t_quotes, [p_line_missing]),
         ('T08 the card: no word that says money moved (the fixed foot sentence aside), no ranking word or superlative, no word of motive outside the quotation', t_card_words, [p_money_moved_word, p_ranking_word, p_superlative, p_motive_word_outside_quotation, p_motive_abbreviation]),
         ('T09 the folder: no pronoun for a person, no person as chooser, no word of motive or of money moved outside the quotations', t_folder_words, [p_pronoun_for_person, p_person_as_chooser]),
         ('T10 claims: fixed strings, 280 characters or fewer, each says committed and no word of money moved', t_claims, [p_claim_without_committed]),
         ('T11 layout: inside the page, no text or bar over another', t_layout, [p_overlap]),
         ('T12 colour: no red; the bars one colour', t_colour, [p_red_fill]),
         ('T13 the one large number: the sum of the 19 rows, at the top, at least twice the size of any other type', t_total, [p_large_number_off, p_large_number_drawn_other, p_large_number_small, p_large_number_low]),
         ('T14 no other dollar figure drawn larger than a row sum; the large number directly over the headline', t_dollar_sizes, [p_dollar_figure_larger, p_line_between_number_and_headline])]


def main():
    D = load()
    nt = npl = okp = fails = 0
    for name, f, plants in TESTS:
        bad = f(D)
        nt += 1
        print(f"{'PASS' if not bad else 'FAIL'}  {name}" + ('' if not bad else ': ' + '; '.join(bad[:5])))
        fails += bool(bad)
        for p in plants:
            npl += 1
            D2 = copy.deepcopy(D)
            p(D2)
            got = f(D2)
            okp += bool(got)
            print(f"   plant {p.__name__[2:]}: {'refused' if got else 'NOT REFUSED'}")
    ok = not fails and okp == npl
    print(f'ENTRY CHECK: {"PASS" if ok else "FAIL"} ({nt - fails} of {nt} tests pass; {okp} of {npl} planted faults refused)')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
