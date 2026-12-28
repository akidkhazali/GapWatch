"""Offline comparison: pass the same HTML to lxml and Scrapling."""
import argparse
from pathlib import Path
import re
from html import escape
from lxml import html
from scrapling import Selector


def normalize(s):
    return ' '.join(s.split())


def tables(raw, backend):
    if backend == 'lxml':
        return [[[normalize(''.join(c.itertext())) for c in r.xpath('./td|./th')]
                 for r in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')]
                for t in html.fromstring(raw).xpath('//table')]
    page = Selector(raw)
    return [[[normalize(c.get_all_text(separator='')) for c in r.xpath('./td|./th')]
             for r in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')]
            for t in page.xpath('//table')]


RANGE = re.compile(r'\$\d+(?:\.\d+)?\s*(?:to|[-–])\s*\$\d+(?:\.\d+)?')


def guidance(grid):
    """Read explicit prior/revised columns without dropping empty cells."""
    matches = []
    for table in grid:
        columns = None
        for row in table:
            prior = [i for i, c in enumerate(row) if re.fullmatch(r'prior target range\s*\d*', c.lower())]
            current = [i for i, c in enumerate(row) if c.lower() == 'revised target range']
            if len(prior) == len(current) == 1:
                columns = (prior[0], current[0], len(row))
                continue
            if columns and row and row[0].lower() in ('adjusted earnings per share', 'adjusted eps'):
                p, c, width = columns
                matches.append((row[p], row[c]) if len(row) == width else None)
    if len(matches) == 1 and matches[0] and all(RANGE.fullmatch(v) for v in matches[0]):
        return matches[0]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('ups', type=Path, help='Saved UPS investor relations release HTML')
    args = ap.parse_args()
    fixture = Path(__file__).resolve().parents[2] / 'src' / 'tests/fixtures/edgar/fls-q2.extract.md'
    # Reconstruct a small HTML table from the SEC text extract, not raw EDGAR HTML.
    rows = [line.strip().split('|')[1:-1] for line in fixture.read_text(encoding='utf-8').splitlines()]
    # Keep the blank metric heading as the first cell.
    assert len(rows[0]) == len(rows[1]) == 3

    def render(grid):
        return '<table>' + ''.join('<tr>' + ''.join(f'<td>{escape(c)}</td>' for c in row) + '</tr>' for row in grid) + '</table>'

    fls, blank = render(rows), render([rows[0], [*rows[1][:2], '']])
    ups = args.ups.read_text(encoding='utf-8')
    assert 'UPS Releases 2Q 2024 Earnings' in ups and '2024 Outlook' in ups
    for name, source, expected in [('Flowserve reconstructed', fls, ('$2.50 - $2.70', '$2.60 – $2.75')),
                                   ('Flowserve blank current cell', blank, None),
                                   ('UPS investor relations HTML', ups, None)]:
        for backend in ('lxml', 'scrapling'):
            grid = tables(source, backend)
            actual = guidance(grid)
            print(f'{name} / {backend}: {len(grid)} tables, {actual or "unknown"}')
            assert grid and actual == expected, (name, backend, actual)
            if name.endswith('blank current cell'):
                assert grid[0][-1][-1] == '' and len(grid[0][-1]) == 3


if __name__ == '__main__':
    main()
