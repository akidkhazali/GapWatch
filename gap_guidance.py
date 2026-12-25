"""Compare evidence-backed guidance ranges; inputs are normalized upstream."""
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal
import re


@dataclass(frozen=True)
class Guidance:
    key: tuple[str, str, str, str]  # CIK, fiscal period, metric/basis, unit
    accepted_at: str
    text: str
    source: str


def _range(text):
    match = re.fullmatch(r'\s*\$(\d+(?:\.\d+)?)\s+(?:to|[-–])\s+\$(\d+(?:\.\d+)?)\s*', text)
    if match:
        lo, hi = map(Decimal, match.groups())
        if lo <= hi:
            return lo, hi
    return None


def extract_walmart_eps(text, accepted_at, source):
    """Extract current FY adjusted EPS from the saved Walmart Markdown layout."""
    stamp = datetime.fromisoformat(accepted_at)
    if stamp.utcoffset() is None or not re.fullmatch(
        r'https://www\.sec\.gov/Archives/edgar/data/104169/\d+/earningsrelease[^/]+\.htm', source
    ):
        return None
    rows = [[c.strip() for c in line.strip().strip('|').split('|') if c.strip()]
            if line.strip().startswith('|') else [] for line in text.splitlines()]
    matches = []
    for i, row in enumerate(rows):
        if len(row) < 3 or row[0] not in ('Metric', 'Consolidated Metric'):
            continue
        header = re.fullmatch(r'FY (\d{4}) (\(updated\)|as of (.+))', row[1])
        if not header:
            continue
        if header[3]:
            expected = f'{stamp:%b}. {stamp.day}, {stamp.year}'
            if header[3] != expected:
                continue
        for values in rows[i + 1:]:
            if len(values) != len(row):
                break
            if values[0] == 'Adjusted EPS':
                matches.append((header[1], values[1]))
    if len(matches) != 1 or _range(matches[0][1]) is None:
        return None
    year, value = matches[0]
    return Guidance(('104169', f'FY{year}', 'adjusted EPS', 'USD/share'), accepted_at, value, source)


def extract_gm_eps(text, accepted_at, source):
    """Read the current range, without using the retrospective column as history."""
    if datetime.fromisoformat(accepted_at).utcoffset() is None or not re.fullmatch(
        r'https://www\.sec\.gov/Archives/edgar/data/1467858/\d+/gmq[1-4]\d{4}pressreleaseandfin\.htm', source
    ):
        return None
    year = None
    current_col = prior_col = 0
    matches = []
    for line in text.splitlines():
        if not line.strip().startswith('|'):
            year = None
            continue
        cells = [c.strip() for c in line.strip().split('|')[1:-1]]
        filled = [(i, c) for i, c in enumerate(cells) if c]
        if len(filled) == 2:
            header = re.fullmatch(r'Updated (\d{4}) Guidance', filled[0][1])
            if header and filled[1][1] == f'Previous {header[1]} Guidance':
                year, current_col, prior_col = header[1], filled[0][0], filled[1][0]
                continue
        if year and cells and cells[0] == 'EPS-diluted-adjusted':
            value = cells[current_col] if len(cells) > prior_col else ''
            matches.append((year, value))
    if len(matches) != 1 or _range(matches[0][1]) is None:
        return None
    year, value = matches[0]
    return Guidance(('1467858', f'FY{year}', 'adjusted diluted EPS', 'USD/share'), accepted_at, value, source)


def compare(current, history, cutoff):
    unknown = {'change': 'unknown'}
    if current is None:
        return unknown
    history = [row for row in history if row is not None]
    at = datetime.fromisoformat(current.accepted_at)
    if cutoff.utcoffset() is None or at.utcoffset() is None or at >= cutoff or not current.source:
        return unknown
    candidates = []
    for row in history:
        if row.key != current.key:
            continue
        stamp = datetime.fromisoformat(row.accepted_at)
        if stamp.utcoffset() is None:
            return unknown
        if stamp < at:
            candidates.append((stamp, row))
    if not candidates or current.key[-1] != 'USD/share':
        return unknown
    latest = max(stamp for stamp, _ in candidates)
    peers = [row for stamp, row in candidates if stamp == latest]
    old_ranges = {_range(row.text) for row in peers}
    new = _range(current.text)
    if not new or len(old_ranges) != 1 or None in old_ranges or any(not row.source for row in peers):
        return unknown
    old = _range(peers[0].text)
    assert old is not None
    if old == new:
        change = 'unchanged'
    elif all(a >= b for a, b in zip(new, old)):
        change = 'raised'
    elif all(a <= b for a, b in zip(new, old)):
        change = 'lowered'
    else:
        change = 'mixed'
    return {'change': change, 'current': asdict(current), 'prior': asdict(peers[0])}


def _sales_cell(text):
    m = re.fullmatch(r'Increase (\d+(?:\.\d+)?)% to (\d+(?:\.\d+)?)%', text)
    if m:
        lo, hi = map(Decimal, m.groups())
        if lo <= hi:
            return lo, hi


def _sales_row(doc, quarter):
    text, accepted, url = doc
    stamp = datetime.fromisoformat(accepted)
    if not re.fullmatch(r'https://www\.sec\.gov/Archives/edgar/data/104169/\d{18}/earningsreleasefy25q'+quarter+r'\.htm', url):
        raise ValueError('unsupported exhibit')
    rows = [[c.strip() for c in line.split('|')] for line in text.splitlines()]
    # Keep empty cells: the next populated column may be historical.
    headers = [i for i, row in enumerate(rows) if len(row)>4 and row[4] in ('Metric','Consolidated Metric')]
    if len(headers) != 1:
        raise ValueError('ambiguous annual header')
    i = headers[0]
    header, row = rows[i], rows[i+1]
    if quarter == '2':
        expected = ('Metric', 'FY 2025 (updated)', 'Consolidated net sales (cc)')
    else:
        expected = ('Consolidated Metric', f'FY 2025 as of {stamp:%b}. {stamp.day}, {stamp.year}', 'Net sales (cc)')
    if (header[4], header[7], row[4]) != expected:
        raise ValueError('unsupported period or basis')
    if sum(expected[2] in cells for cells in rows) != 1:
        raise ValueError('ambiguous sales row')
    bounds = _sales_cell(row[7])
    if not bounds:
        raise ValueError('missing or invalid current range')
    lo, hi = bounds
    evidence = dict(source=url, accepted_at=accepted, header=header[7], label=row[4], text=row[7],
                    range_pct=list(map(str, bounds)), midpoint_pct=str((lo+hi)/2), width_pp=str(hi-lo))
    return stamp, bounds, evidence, header[10], row[10]


def compare_walmart_sales(prior, current, cutoff) -> dict:
    """FY25 Q2/Q3 Markdown extracts: (text, SEC acceptance ISO, exhibit URL)."""
    try:
        start = datetime.fromisoformat(prior[1])
        end = datetime.fromisoformat(current[1])
        if not start < end < cutoff:
            return {'change': 'unknown', 'reason': 'ineligible timestamps'}
    except (TypeError, ValueError, IndexError, KeyError):
        return {'change': 'unknown', 'reason': 'missing or invalid disclosure timestamp'}
    try:
        if not all(isinstance(doc[0], str) for doc in (prior, current)):
            raise ValueError('missing disclosure text')
        start, old, before, _, _ = _sales_row(prior, '2')
        end, new, after, label, repeated = _sales_row(current, '3')
        if not start < end < cutoff:
            raise ValueError('ineligible timestamps')
        if label != f'FY 2025 as of {start:%b}. {start.day}, {start.year}' or _sales_cell(repeated) != old:
            raise ValueError('prior column mismatch')
    except (ValueError, TypeError, IndexError) as exc:
        return {'change':'unknown', 'reason':str(exc)}
    delta = (sum(new)-sum(old))/2
    width = (new[1]-new[0])-(old[1]-old[0])
    direction = 'unchanged' if new == old else 'mixed'
    if new != old:
        if new[0] >= old[0] and new[1] >= old[1]:
            direction = 'raised'
        elif new[0] <= old[0] and new[1] <= old[1]:
            direction = 'lowered'
    return dict(metric='FY2025 consolidated net sales growth (constant currency)',
                prior=before, current=after, revision_pp=str(delta), change=direction,
                width_change='narrowed' if width < 0 else 'widened' if width > 0 else 'unchanged')

