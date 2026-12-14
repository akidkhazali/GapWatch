"""Rank point-in-time S&P 500 members by trailing premarket dollar volume."""
import argparse
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta
import json
from statistics import median

from audit_midpoints import ET, ROOT, collect, membership, request, summarize, xc
from gapwatch import timestamp


def dollars(day, symbols):
    cache = ROOT / 'sip-premarket-dollar-volume-v1'
    cache.mkdir(exist_ok=True)
    path = cache / f'{day}.json'
    if path.exists():
        saved = json.loads(path.read_text(encoding='utf8'))
        if saved['symbols'] == symbols:
            return saved['totals']
    start = datetime.combine(date.fromisoformat(day), time(4), ET)
    end = datetime.combine(start.date(), time(9, 30), ET)
    totals = dict.fromkeys(symbols, 0.0)
    for i in range(0, len(symbols), 100):
        for page in request('bars', dict(symbols=','.join(symbols[i:i+100]), feed='sip', asof='-',
                                         timeframe='5Min', adjustment='raw', limit=10000,
                                         start=start.isoformat(), end=end.isoformat())):
            for symbol, bars in (page.get('bars') or {}).items():
                totals[symbol] += sum(b['vw'] * b['v'] for b in bars if start <= timestamp(b['t']) < end)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(symbols=symbols, totals=totals)), encoding='utf8')
    tmp.replace(path)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('monday', type=date.fromisoformat)
    parser.add_argument('--rank-only', action='store_true')
    args = parser.parse_args()
    monday = args.monday
    if monday.weekday() != 0:
        parser.error('Start date must be a Monday')
    cal = xc.get_calendar('XNYS', start=str(monday-timedelta(days=60)), end=str(monday+timedelta(days=7)))
    history = [str(d.date()) for d in cal.sessions_in_range(str(monday-timedelta(days=50)), str(monday-timedelta(days=1)))][-20:]
    assert len(history) == 20
    book = membership()
    effective = sorted(book)
    candidates = sorted(book[effective[bisect_right(effective, str(monday))-1]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        totals = list(pool.map(lambda day: dollars(day, candidates), history))
    scores = {s: median(t[s] for t in totals) for s in candidates}
    top = sorted(candidates, key=lambda s: (-scores[s], s))[:100]
    assert len(top) == 100 and scores[top[-1]] > 0
    out = dict(week=str(monday), ranking_sessions=history, ranking={s:scores[s] for s in top})
    path = ROOT / f'liquid100-{monday}.json'
    path.write_text(json.dumps(out, indent=2), encoding='utf8')
    print(f'{monday}: ranked {len(candidates)} candidates; top 100 saved to {path}', flush=True)
    if args.rank_only:
        return
    days = [str(d.date()) for d in cal.sessions_in_range(str(monday), str(monday+timedelta(days=4)))
            if datetime.combine(d.date(), time(10, 30), ET) <= datetime.now(ET)]
    members = set(top)
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda day: dict(day=day, **summarize(members, collect(day, members))), days))
    out['coverage'] = rows
    path.write_text(json.dumps(out, indent=2), encoding='utf8')
    print(f'{len(rows)} completed sessions: {sum(r["joined"] for r in rows)}/{sum(r["expected"] for r in rows)} joined', flush=True)


if __name__ == '__main__':
    main()
