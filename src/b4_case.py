"""Build a private, offline browser edition of the existing B4 replay."""
import argparse
import json
import os
import re
from datetime import datetime
from pathlib import Path
import webbrowser

from gap_evidence import exhibit
from gap_guidance import compare_walmart_sales
from wmt_b4 import replay

ROOT = Path(os.environ['LOCALAPPDATA']) / 'GapWatch'
OPEN = datetime.fromisoformat('2024-11-19T09:30:00-05:00')


def case_data():
    for symbol in ('WMT', 'SPY'):
        actions = json.loads((ROOT / f'{symbol}-b4-actions.json').read_bytes())
        if actions != {'corporate_actions': {}, 'next_page_token': None}:
            raise ValueError('Corporate actions need review')
    prior = exhibit(2, '000010416924000131', '2024-08-15T06:59:32-04:00')
    current = exhibit(3, '000010416924000170', '2024-11-19T06:59:42-05:00')
    rows = [doc[0].splitlines()[3] for doc in (prior, current)]
    match = re.search(r'Increase [\d.]+% to [\d.]+%', rows[1])
    if not match:
        raise ValueError('November guidance range unavailable')
    row = rows[1].replace(match[0], '', 1)
    lines = current[0].splitlines(keepends=True)
    lines[3] = lines[3].replace(match[0], '', 1)
    missing = compare_walmart_sales(prior, (''.join(lines), *current[1:]), OPEN)
    result = compare_walmart_sales(prior, current, OPEN)
    market = []
    for key in ('morning', 'D1'):
        wmt, spy, model = replay(key)
        market.append([f'{wmt:+.4f}%', f'{spy:+.4f}%', f'{wmt-spy:+.4f} pp'])
    return dict(rows=rows, missingRow=row, missing=missing, guidance=result,
                market=market, scenarios=model['revision_percent'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-open', action='store_true')
    args = parser.parse_args()
    out = ROOT / 'WMT-Case.html'
    try:
        payload = json.dumps(case_data(), default=str).replace('<', r'\u003c')
        template = Path(__file__).with_suffix('.html').read_text(encoding='utf-8')
        out.write_text(template.replace('__CASE_DATA__', payload), encoding='utf-8')
    except (OSError, ValueError, IndexError, KeyError, ArithmeticError, TypeError) as exc:
        out.unlink(missing_ok=True)
        raise SystemExit(f'Case unavailable: {exc}') from exc
    print(out)
    if not args.no_open and not webbrowser.open(out.as_uri()):
        raise SystemExit('Could not open the browser. Open the printed file directly.')


if __name__ == '__main__':
    main()
