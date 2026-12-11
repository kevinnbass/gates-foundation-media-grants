"""Shared paths (all inside this folder) and helpers. Tables under record/ are plain tab-separated text (no quoting); the tables
the build writes are plain tab-separated text too. Nothing is removed and no file is overwritten."""
import csv, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REC = ROOT / 'record'
ORGS = REC / 'organisations.tsv'          # expected/committed/organisations.tsv of this repository, held whole
GRANTS = REC / 'grants_of_the_19.tsv'     # the 73 grants behind the 19 rows, with the purpose the foundation's list prints
WHOLE = REC / 'whole_list.tsv'            # the foundation's whole list as this repository holds it: sum, grants, years (one row)
BAND = REC / 'band_lines.tsv'             # the purpose lines that could stand at the top of a card of these rows (none stands on this one)

# the 19 rows: the name in organisations.tsv and the label the card prints (the card's order is the order of the sum)
LABELS = {'NPR': 'NPR', 'The Guardian': 'The Guardian', 'The Telegraph': 'The Telegraph', 'Le Monde': 'Le Monde',
          'GBH (WGBH)': 'GBH (WGBH)', 'Semafor': 'Semafor', 'Univision': 'Univision', 'El País': 'El País',
          'Der Spiegel': 'Der Spiegel', 'WETA (producer of PBS NewsHour)': 'WETA (producer of PBS NewsHour)', 'CNN': 'CNN',
          'NBCUniversal (NBC News)': 'NBCUniversal (NBC News)', 'BBC': 'BBC',
          'Foreign Policy (The Slate Group)': 'Foreign Policy (The Slate Group)', 'Financial Times': 'Financial Times',
          'Associated Press': 'The Associated Press', 'The Economist Group': 'The Economist Group', 'The Atlantic': 'The Atlantic',
          'The Independent': 'The Independent'}
FLOOR = 1500000
COUNTRIES = {'US', 'UK', 'France', 'Germany', 'Spain'}
# the entry's name and place (the one variable that holds them), and the grants at the top of the card: none. This card
# draws no purpose line; the total of the 19 rows is its one large number.
ENTRY = 'GN3-well-known-western-news-names-no-purpose-line'
BAND_ON_CARD = []
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def read_tsv(p):
    """Plain tab-separated text, no quoting: a quotation mark is an ordinary character."""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_tsv(path, header, rows):
    with open(path, 'x', encoding='utf-8', newline='') as fh:
        fh.write('\t'.join(header) + '\n')
        for r in rows:
            cells = [str(r[c]) for c in header]
            if any('\t' in c or '\n' in c for c in cells):
                raise SystemExit(f'a cell holds a tab or a line break: {cells[0]}')
            fh.write('\t'.join(cells) + '\n')


def usd(n):
    return f'${int(n):,}'


def month_year(date):
    y, m = date[:7].split('-')
    return f'{MONTHS[int(m) - 1]} {y}'


def years(first, last, n):
    return f'1 grant, {first}' if int(n) == 1 else f'{n} grants, {first} to {last}'
