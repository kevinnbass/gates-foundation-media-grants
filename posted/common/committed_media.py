"""The media grants of the foundation's list of committed grants, joined from this repository's own tables.

data/committed/grants_committed.tsv holds every grant on the list (42,796 rows; the purpose column is not published here);
data/committed/grantee_classification.tsv holds the class of every listed grantee name. A grant counts as a grant to a media
organisation when its exact listed grantee name has one of the three media classes. Each row returned carries the columns the
figures under posted/ use; no value is changed. Standard library only; reads nothing outside the repository."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / 'committed'
CATEGORY = {'news_outlet': 'News outlet', 'journalism_org': 'Journalism organisation', 'media_content': 'Other media producer'}
CLASSES = list(CATEGORY.values())


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def all_grants(data=DATA):
    """Every row of the list, as published here (dict per grant, in the list's order)."""
    return read_tsv(Path(data) / 'grants_committed.tsv')


def classification(data=DATA):
    return {r['grantee']: r for r in read_tsv(Path(data) / 'grantee_classification.tsv')}


def media_grants(data=DATA):
    """The grants to media organisations, in the list's order, with the figure columns:
    grant_id, date_committed (YYYY-MM), year, grantee_as_listed, amount_usd (int), duration_months, division, topic, region_served,
    grantee_city, grantee_state, grantee_country (the country printed on the grant's own row), organisation_on_figure,
    category, organisation_country_on_figure (the one country the classification gives the organisation)."""
    cls = classification(data)
    out = []
    for g in all_grants(data):
        c = cls.get(g['grantee'])
        if c is None or c['class'] not in CATEGORY:
            continue
        out.append({'grant_id': g['grant_id'], 'date_committed': g['date'], 'year': g['year'], 'grantee_as_listed': g['grantee'],
                    'amount_usd': int(g['amount_usd']), 'duration_months': g['months'], 'division': g['division'], 'topic': g['topic'],
                    'region_served': g['region_served'], 'grantee_city': g['city'], 'grantee_state': g['state'],
                    'grantee_country': g['country'], 'grantee_website': g['website'], 'organisation_on_figure': c['display_name'],
                    'category': CATEGORY[c['class']], 'organisation_country_on_figure': c['country']})
    return out




def organisations(rows):
    """One entry per organisation_on_figure: category, total_usd, grants, first_year, last_year, names_as_filed, grant ids."""
    orgs = {}
    for r in rows:
        o = orgs.setdefault(r['organisation_on_figure'], {'organisation': r['organisation_on_figure'], 'category': r['category'],
                                                          'country': r['organisation_country_on_figure'], 'total_usd': 0, 'grants': 0,
                                                          'years': [], 'names': set(), 'grant_ids': []})
        o['total_usd'] += r['amount_usd']
        o['grants'] += 1
        o['years'].append(r['year'])
        o['names'].add(r['grantee_as_listed'])
        o['grant_ids'].append(r['grant_id'])
    for o in orgs.values():
        o['first_year'], o['last_year'] = min(o['years']), max(o['years'])
        o['names_as_filed'] = ' | '.join(sorted(o['names']))
    return orgs


def update_line(data=DATA):
    """The update line of the saved list, as data/committed/SOURCE.tsv records it."""
    return read_tsv(Path(data) / 'SOURCE.tsv')[0]['updated_line'].strip('"')


def write_tsv(path, header, rows):
    """Plain tab-separated lines, no quoting; a cell may not hold a tab or a line break."""
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        fh.write('\t'.join(header) + '\n')
        for r in rows:
            cells = [str(c) for c in r]
            if any('\t' in c or '\n' in c for c in cells):
                raise ValueError(f'tab or line break in a cell: {cells}')
            fh.write('\t'.join(cells) + '\n')


ROW_COLUMNS = ['grant_id', 'date_committed', 'grantee_as_listed', 'amount_usd', 'division', 'region_served', 'grantee_country',
               'organisation_on_figure', 'category', 'organisation_country_on_figure']


def write_rows(path, rows):
    """rows.tsv: the grant rows a figure counts, with the columns of the two published tables they are joined from."""
    write_tsv(path, ROW_COLUMNS, [[r[c] for c in ROW_COLUMNS] for r in rows])


class Facts:
    """facts.tsv: key, value, how it is counted (file, rows, column)."""

    def __init__(self):
        self.rows, self.values = [], {}

    def add(self, key, value, how):
        if key in self.values:
            raise KeyError(f'fact {key} twice')
        self.values[key] = value
        self.rows.append([key, value, how])
        return value

    def write(self, path):
        write_tsv(path, ['key', 'value', 'how'], self.rows)
