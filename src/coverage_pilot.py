"""Compare historical SIP price proxies without testing any model."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta
from pathlib import Path
import json
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
from gapwatch import alpaca_keys, audit_prices, fetch, timestamp

STOCKS = 'AAPL MSFT NVDA AVGO AMD CRM ORCL ADBE CSCO IBM INTC QCOM AMAT MU TXN NOW INTU PLTR PANW ANET'.split()
BENCHMARKS = ['XLK', 'SPY']
SYMBOLS = STOCKS + BENCHMARKS
ET = ZoneInfo('America/New_York')


def midpoint(rows, cutoff, *, strict=False):
    cutoff = timestamp(cutoff)
    eligible = (q for q in rows if cutoff - timedelta(minutes=2) <= timestamp(q['t']) <= cutoff
                and (not strict or timestamp(q['t']) < cutoff)
                and 0 < q['bp'] <= q['ap'] and q['bs'] > 0 and q['as'] > 0)
    q = max(eligible, key=lambda q: q['t'], default=None)
    return {'close': (q['bp'] + q['ap']) / 2, 'quote_time': q['t'],
            'bid': q['bp'], 'ask': q['ap']} if q else None


def quote_snapshots(day, keys, cutoffs):
    quotes = {s: {} for s in SYMBOLS}
    headers = {k.replace('_', '-'): v for k, v in keys.items()}
    for hour, minute in cutoffs:
        end = datetime.combine(date.fromisoformat(day), time(hour, minute), ET)
        params = dict(symbols=','.join(SYMBOLS), feed='sip', start=(end-timedelta(minutes=2)).isoformat(),
                      end=end.isoformat(), limit=10000)
        best = dict.fromkeys(SYMBOLS)
        while True:
            page = fetch('https://data.alpaca.markets/v2/stocks/quotes?' + urlencode(params), headers)
            for symbol, rows in (page.get('quotes') or {}).items():
                candidate = midpoint(rows, end.isoformat(), strict=(hour, minute) == (9, 30))
                current = best[symbol]
                if candidate and (not current or candidate['quote_time'] >= current['quote_time']):
                    best[symbol] = candidate
            if not page.get('next_page_token'):
                break
            params['page_token'] = page['next_page_token']
        for symbol in SYMBOLS:
            quotes[symbol][f'{hour:02}:{minute:02}'] = best[symbol]
    return quotes


def session(day, keys):
    bars = audit_prices(SYMBOLS, [day], keys)['symbols']
    quotes = quote_snapshots(day, keys, [(9, 0), (10, 0)])
    return {'day': day, 'bars': {s: bars[s][0] for s in SYMBOLS}, 'midpoints': quotes}


def summarize(sessions):
    def complete(row):
        return bool(row['09:00'] and row['10:00'])
    result = {}
    for proxy in ('bars', 'midpoints'):
        days = [s[proxy] for s in sessions]
        result[proxy] = {'stocks': sum(complete(d[s]) for d in days for s in STOCKS),
                         'benchmarks': {b: {'days': sum(complete(d[b]) for d in days),
                                            'joined': sum(complete(d[b]) and complete(d[s])
                                                          for d in days for s in STOCKS)}
                                        for b in BENCHMARKS}}
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dates', nargs='+')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    keys = alpaca_keys()
    if not all(keys.values()):
        parser.error('Configure local Alpaca credentials first')
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda d: session(d, keys), sorted(set(args.dates))))
    args.output.write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps(summarize(results), indent=2))
