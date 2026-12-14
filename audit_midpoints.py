"""Audit all session-effective S&P 500 members using historical SIP quotes."""
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from hashlib import sha256
import json

from coverage_pilot import ET, midpoint
from export_archive import ROOT, membership, request, xc

CUTOFFS = ('09:00', '09:30', '10:00')
COHORTS = {'before': ('2026-11-16', '2026-11-20'),
           'after': ('2026-12-07', '2026-12-11')}


def collect(day, members, *, with_spreads=False):
    symbols = ','.join(sorted(members | {'SPY'}))
    key = sha256(symbols.encode()).hexdigest()[:16]
    cache = ROOT / ('sip-strict-2min-with-spreads-v1' if with_spreads
                    else 'sp500-midpoints-sip-strict-2min-v1')
    cache.mkdir(exist_ok=True)
    path = cache / f'{day}-{key}.json'
    if path.exists():
        return json.loads(path.read_text(encoding='utf8'))
    result = {}
    for cutoff in CUTOFFS:
        end = datetime.combine(datetime.fromisoformat(day).date(), time.fromisoformat(cutoff), ET)
        selected = result[cutoff] = {}
        tickers = symbols.split(',')
        for i in range(0, len(tickers), 100):
            for page in request('quotes', dict(symbols=','.join(tickers[i:i+100]), feed='sip', asof='-',
                                               limit=10000, start=(end-timedelta(minutes=2)).isoformat(),
                                               end=end.isoformat())):
                for symbol, rows in (page.get('quotes') or {}).items():
                    candidate = midpoint(rows, end.isoformat(), strict=cutoff == '09:30')
                    if candidate and (symbol not in selected or candidate['quote_time'] > selected[symbol]['quote_time']):
                        selected[symbol] = candidate
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(result), encoding='utf8')
    tmp.replace(path)
    return result


def summarize(members, snapshots):
    context, opening, outcome = (snapshots[t] for t in CUTOFFS)
    spy = 'SPY' in opening and 'SPY' in outcome
    pairs = members & opening.keys() & outcome.keys()
    return dict(expected=len(members), stock_pairs=len(pairs), spy_days=int(spy),
                joined=len(pairs) if spy else 0,
                missing_0900=len(members-context.keys()),
                joined_0900=len(members & context.keys() & outcome.keys()) if 'SPY' in context and 'SPY' in outcome else 0,
                missing_0930=sorted(members-opening.keys()), missing_1000=sorted(members-outcome.keys()))


def main():
    book = membership()
    effective = sorted(book)
    cal = xc.get_calendar('XNYS', start='2026-11-01', end='2026-12-31')
    jobs = [(cohort, d.date().isoformat()) for cohort, bounds in COHORTS.items()
            for d in cal.sessions_in_range(*bounds)]
    assert len({d for _, d in jobs}) == len(jobs) == 10

    def audit(job):
        cohort, day = job
        members = book[effective[bisect_right(effective, day)-1]]
        return dict(cohort=cohort, day=day, **summarize(members, collect(day, members)))

    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(audit, jobs))
    (ROOT / 'sp500-midpoint-audit.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    for row in rows:
        print({k: len(v) if isinstance(v, list) else v for k, v in row.items()}, flush=True)


if __name__ == '__main__':
    main()
