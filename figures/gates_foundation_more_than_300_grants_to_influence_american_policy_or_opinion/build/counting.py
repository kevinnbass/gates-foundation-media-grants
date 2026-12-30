"""shared by tables.py and (copied) by build/count.py: reads the foundation's own list and sorts by the saved decisions"""
import csv, html, re
from pathlib import Path
LIST = 'gates_committed_grants_updated_20261215.csv'
KINDS = ('policy', 'opinion', 'both')
FOREIGN = r'foreign (aid|assistance)|development assistance|\bODA\b'
SCHOOL = r'school|student|teach|colleges?\b|postsecondary|post-secondary|higher ed|education|educators?|early learning|early childhood|pre-?k\b|literacy|common core|academic|graduation|vpk\b'


def grants(folder):
    text = (Path(folder)/LIST).read_text(encoding='utf-8-sig')
    first, rest = text.split('\n', 1)
    if '15 December, 2026' not in first:
        raise ValueError('another list')
    rows = list(csv.DictReader(rest.splitlines(True)))
    for r in rows:
        r['words'] = ' '.join(html.unescape(html.unescape(r['PURPOSE'])).split())
        r['dollars'] = int(r['AMOUNT COMMITTED'])
        r['page'] = 'https://www.gatesfoundation.org/about/committed-grants/'+r['DATE COMMITTED'].replace('-', '/')+'/'+r['GRANT ID'].lower()
    return rows
