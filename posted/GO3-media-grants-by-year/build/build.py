"""O3 overview figure (posted as GO3). Run from the repository root:
  python3 -I -B posted/GO3-media-grants-by-year/build/build.py --out <folder> [--page-only]
Writes figure.html (the page); without --page-only also renders figure.png (3000 x 3000), figure_1200.png, figure_560.png and
elements.tsv with Playwright's Chromium (or the executable named by POSTED_CHROMIUM)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from figlib import build  # noqa: E402
from figspecs import O3  # noqa: E402
SPEC, SOURCES = O3()
if __name__ == '__main__':
    out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else None
    if out is None:
        raise SystemExit('usage: build.py --out <folder> [--page-only]')
    build(SPEC, out, SOURCES, page_only='--page-only' in sys.argv)
