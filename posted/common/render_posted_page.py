"""Write POSTED.md from posted.tsv: the page of every figure of this repository that its author has posted on X.

Run from the repository root: python3 -I -B posted/common/render_posted_page.py [--check]
With --check it writes nothing and exits 1 if POSTED.md differs from what posted.tsv gives. Every count on the page is counted here."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}


def page():
    with open(ROOT / 'posted.tsv', encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    under = [r for r in rows if r['file'].startswith('posted/')]
    same = sum(1 for r in rows if r['x_image_same_bytes'] == 'yes')
    folders = [ROOT / '/'.join(r['file'].split('/')[:2]) for r in under]
    quoting = sum(1 for d in folders if (d / 'quotes.tsv').is_file())
    pages = len(json.loads((ROOT / 'posted' / 'GQ1-six-grants-in-the-foundations-own-words' / 'input' / 'six.json').read_text(encoding='utf-8'))['six'])
    lines = [
        '# The figures as posted',
        '',
        'Every figure of this repository that its author has posted on X: the post, its time, and the file in this repository that the posted',
        'picture was made from. The same rows are in [posted.tsv](posted.tsv). The time of a post is read from the number in its address.',
        '',
        '| Posted (US Central) | Posted (UTC) | Post | Figure | File | SHA-256 of the file | Picture downloaded from the post | Its SHA-256 | Same bytes | Match score |',
        '|---|---|---|---|---|---|---|---|---|---|',
    ]
    for r in rows:
        pid = r['post'].rsplit('/', 1)[1]
        lines.append(f"| {r['posted_us_central']} | {r['posted_utc']} | [{pid}]({r['post']}) | {r['title']} | [{r['file']}]({r['file']}) | `{r['sha256']}` | "
                     f"{r['x_image']} | `{r['x_image_sha256']}` | {r['x_image_same_bytes']} | {r['x_match_score']} |")
    lines += [
        '',
        f'The picture of each post was downloaded from X by its post number. For {WORDS[same]} of the {WORDS[len(rows)]} posts it has the same bytes as the file here;',
        f'for the other {WORDS[len(rows) - same]}, X re-encoded the picture as JPEG, so its bytes differ from the file. The match score compares the',
        'downloaded picture with the file as two small grey pictures; a score of 1.0 means the same picture. It was computed when the',
        'pictures were downloaded. The downloaded pictures are not in this repository.',
        '',
        f"The first figure is one of the three that `reproduce.py` rebuilds (see [README.md](README.md), \"Reproduce\"). The {WORDS[len(under)]} figures under",
        '[posted/](posted/) are drawn from the foundation\'s list of committed grants and the classification of its media grantees, both in',
        '[data/committed/](data/committed/); the list is published here with its purpose column omitted. Each figure\'s folder holds the',
        'picture, the tables behind every mark and printed number, its build script with its inputs, and REPRODUCE.md, directions for',
        f'rebuilding it; `python3 -I reproduce_posted.py --figure all` rebuilds all of them. {WORDS[quoting].capitalize()} of the figures quote purposes as',
        f'the foundation\'s list states them; one of those also shows the foundation\'s own pages for {WORDS[pages]} of its media grants, a selection',
        'and not a sample. Only the quoted purposes are in this repository.',
        '',
        'A grant on the list is a commitment: the list does not show what was paid, and a grant record shows money and its stated purpose,',
        'not what an organisation published. The counts were made by script from those two tables. The readers and checkers were language',
        'models: see [How the tables were read and checked](README.md#how-the-tables-were-read-and-checked).',
        '',
        'This page is written by `posted/common/render_posted_page.py` from posted.tsv.',
    ]
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    text = page()
    if '--check' in sys.argv:
        ok = (ROOT / 'POSTED.md').read_text(encoding='utf-8') == text
        print('POSTED.md equals posted.tsv' if ok else 'POSTED.md differs from posted.tsv')
        sys.exit(0 if ok else 1)
    (ROOT / 'POSTED.md').write_text(text, encoding='utf-8')
    print('POSTED.md written')
