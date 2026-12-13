"""Phase 1 data checks. No orders or predictions."""
import argparse
from datetime import date, datetime, time, timedelta, timezone
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


def timestamp(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError('Timestamp must include a timezone offset')
    return result


def overnight_filings(rows, cik, start, cutoff):
    start, cutoff = timestamp(start), timestamp(cutoff)
    if start >= cutoff:
        raise ValueError('Start must precede cutoff')
    result = {}
    for form, accession, accepted, document in zip(*(rows[k] for k in
            ('form', 'accessionNumber', 'acceptanceDateTime', 'primaryDocument')), strict=True):
        if form == '8-K' and accepted and start < timestamp(accepted) <= cutoff:
            url = f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace(chr(45), "")}/{document}'
            result.setdefault(accession, dict(accession=accession, accepted=accepted, url=url))
    return sorted(result.values(), key=lambda x: timestamp(x['accepted']))


def coverage(bars, sessions):
    eastern = ZoneInfo('America/New_York')
    closes = sorted((timestamp(b['t']) + timedelta(minutes=1), b['c']) for b in bars)
    output = []
    for session in sessions:
        day = date.fromisoformat(session)
        row = {'session': session}
        for hour in (9, 10):
            cutoff = datetime.combine(day, time(hour), eastern).astimezone(timezone.utc)
            match = next(((t, value) for t, value in reversed(closes)
                          if cutoff - timedelta(minutes=2) <= t <= cutoff), None)
            row[f'{hour:02}:00'] = (dict(close=match[1], bar_end=match[0].isoformat())
                                    if match else None)
        output.append(row)
    return output


def fetch(url, headers):
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sec = sub.add_parser('filings')
    sec.add_argument('cik', type=int)
    sec.add_argument('--start', required=True)
    sec.add_argument('--cutoff', required=True)
    audit = sub.add_parser('audit')
    audit.add_argument('sessions', nargs='+', help='Explicit US trading dates (YYYY-MM-DD)')
    audit.add_argument('--symbols', required=True, help='Comma-separated stocks and ETFs')
    args = parser.parse_args()
    if args.command == 'filings':
        if not (agent := os.getenv('SEC_USER_AGENT')):
            parser.error('Set SEC_USER_AGENT to your project name and contact email')
        data = fetch(f'https://data.sec.gov/submissions/CIK{args.cik:010}.json', {'User-Agent': agent})
        output = overnight_filings(data['filings']['recent'], args.cik, args.start, args.cutoff)
    else:
        keys = {k: os.getenv(k) for k in ('APCA_API_KEY_ID', 'APCA_API_SECRET_KEY')}
        if not all(keys.values()):
            parser.error('Set APCA_API_KEY_ID and APCA_API_SECRET_KEY in your environment')
        symbols = list(dict.fromkeys(s.strip().upper() for s in args.symbols.split(',') if s.strip()))
        if not symbols:
            parser.error('Specify at least one symbol')
        eastern = ZoneInfo('America/New_York')
        grouped = {s: [] for s in symbols}
        sessions = sorted(set(args.sessions))
        for session in sessions:
            day = date.fromisoformat(session)
            params = dict(symbols=','.join(symbols), timeframe='1Min', feed='sip', adjustment='raw',
                          start=datetime.combine(day, time(8, 55), eastern).isoformat(),
                          end=datetime.combine(day, time(10), eastern).isoformat())
            while True:
                data = fetch('https://data.alpaca.markets/v2/stocks/bars?' + urlencode(params), keys)
                for symbol, rows in (data.get('bars') or {}).items():
                    grouped[symbol].extend(rows)
                if not (token := data.get('next_page_token')):
                    break
                params['page_token'] = token
        output = {symbol: coverage(bars, sessions) for symbol, bars in grouped.items()}
        output = {'feed': 'sip', 'complete_pairs': sum(row['09:00'] is not None and row['10:00'] is not None
                  for rows in output.values() for row in rows), 'expected_pairs': len(symbols) * len(sessions),
                  'symbols': output}
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
