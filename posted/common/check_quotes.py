"""Compare the quotations a figure prints with the purposes in the foundation's own download of its list of committed grants.

This repository does not publish the list's purpose column. To check the quoted purposes, obtain the download from the address in
data/committed/SOURCE.tsv (a later download can differ; the copy used for the figures has the SHA-256 given there) and run, from the
repository root:
  python3 -I -B posted/common/check_quotes.py <the download (CSV)> posted/<figure>/quotes.tsv [...]
A quotation is the purpose from its first word, white space made single; a quotation that ends with ' ...' is cut, and the part before
the mark must be the start of the purpose; the words in red must lie inside the quotation. Prints one line per quotation and, last,
QUOTES MATCH or QUOTES DIFFER. Reads only the files named; writes nothing."""
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def purposes(path):
    raw = Path(path).read_bytes()
    lines = raw.decode('utf-8-sig').splitlines(True)
    start = next(i for i, ln in enumerate(lines) if ln.upper().startswith('GRANT ID') or ln.startswith('"GRANT ID"'))
    rows = csv.DictReader(lines[start:])
    return {r['GRANT ID']: ' '.join(r['PURPOSE'].split()) for r in rows}, hashlib.sha256(raw).hexdigest()


def main(csv_path, tables):
    pur, digest = purposes(csv_path)
    with open(ROOT / 'data' / 'committed' / 'SOURCE.tsv', encoding='utf-8', newline='') as fh:
        want = next(csv.DictReader(fh, delimiter='\t'))['sha256']
    print(f"download SHA-256 {digest[:16]}... {'equals' if digest == want else 'differs from'} the copy the figures used ({want[:16]}...)")
    ok = True
    for t in tables:
        with open(t, encoding='utf-8', newline='') as fh:
            rows = list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
        for r in rows:
            q = r['quotation_as_printed']
            body = q[1:-1] if q.startswith('"') and q.endswith('"') else q
            cut = body.endswith(' ...')
            if cut:
                body = body[:-4]
            p = pur.get(r['grant_id'])
            good = p is not None and (p.startswith(body) if cut else p == body)
            red = r.get('words_in_red', '')
            good &= (not red) or red in body
            ok &= good
            print(f"{'MATCH' if good else 'DIFFER'} | {Path(t).parent.name} {r['grant_id']} {'(cut) ' if cut else ''}{body[:60]}")
    print('QUOTES MATCH' if ok else 'QUOTES DIFFER')
    return 0 if ok else 1


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit('usage: check_quotes.py <download.csv> <quotes.tsv> [...]')
    sys.exit(main(sys.argv[1], sys.argv[2:]))
