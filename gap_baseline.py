"""Development-only gap continuation/fade check; no fitted model."""


def measure(previous_close, split_ratio, opening, later, spy_open, spy_later):
    gap = opening * split_ratio / previous_close - 1 if all((previous_close, split_ratio, opening)) else None
    relative = later / opening - spy_later / spy_open if all((opening, later, spy_open, spy_later)) else None
    continuation = ((gap > 0) - (gap < 0)) * relative if gap is not None and relative is not None else None
    return dict(gap=gap, relative_return=relative, continuation=continuation,
                fade=-continuation if continuation is not None else None)


def main():
    import json
    from datetime import datetime, time
    from statistics import mean
    from audit_midpoints import ROOT, ET, collect, request, xc
    from gapwatch import timestamp

    week = '2026-11-23'
    roster = json.loads((ROOT / f'liquid100-{week}.json').read_text())
    members = set(roster['ranking'])
    cal = xc.get_calendar('XNYS', start='2026-11-01', end='2026-11-30')
    rows = []

    def bars(symbols, start, end, timeframe, adjustment):
        out = {}
        for page in request('bars', dict(symbols=','.join(sorted(symbols)), feed='sip', asof='-',
                                         timeframe=timeframe, adjustment=adjustment, limit=10000,
                                         start=start.isoformat(), end=end.isoformat())):
            for symbol, values in (page.get('bars') or {}).items():
                out.setdefault(symbol, []).extend(values)
        return out

    for session in cal.sessions_in_range(week, '2026-11-27'):
        day = str(session.date())
        previous = cal.previous_session(session).date()
        p0 = datetime.combine(previous, time(0), ET)
        p1 = datetime.combine(session.date(), time(0), ET)
        start, end = p1.replace(hour=4), p1.replace(hour=9, minute=30)
        raw_close = bars(members, p0, p1, '1Day', 'raw')
        adjusted_close = bars(members, p0, p1, '1Day', 'split')
        raw_pm = bars(members, start, end, '5Min', 'raw')
        adjusted_pm = bars(members, start, end, '5Min', 'split')
        quotes = collect(day, members)

        def price(symbol, cutoff):
            return quotes[cutoff].get(symbol, {}).get('close')

        for symbol in sorted(members):
            raw = [b['c'] for b in raw_close.get(symbol, []) if timestamp(b['t']).astimezone(ET).date() == previous]
            adj = [b['c'] for b in adjusted_close.get(symbol, []) if timestamp(b['t']).astimezone(ET).date() == previous]
            pm = {b['t']: b for b in raw_pm.get(symbol, []) if start <= timestamp(b['t']) < end}
            adj_pm = {b['t']: b for b in adjusted_pm.get(symbol, []) if b['c'] > 0}
            common = pm.keys() & adj_pm.keys()
            factor = None
            if len(raw) == len(adj) == 1 and raw[0] > 0 and adj[0] > 0 and common:
                t = max(common)
                if pm[t]['c'] > 0:
                    factor = (adj_pm[t]['c'] / pm[t]['c']) / (adj[0] / raw[0])
            opening, later = price(symbol, '09:30'), price(symbol, '10:00')
            spy_open, spy_later = price('SPY', '09:30'), price('SPY', '10:00')
            rows.append(dict(day=day, symbol=symbol, previous_session=str(previous),
                             previous_raw_close=raw[0] if len(raw) == 1 else None,
                             split_ratio=factor, premarket_volume=sum(b['v'] for b in pm.values()),
                             opening=opening, later=later, spy_open=spy_open, spy_later=spy_later,
                             **measure(raw[0] if len(raw) == 1 else None, factor, opening, later, spy_open, spy_later)))
    path = ROOT / 'gap-baseline-development.json'
    path.write_text(json.dumps(rows, indent=2), encoding='utf8')
    assert len({(r['day'], r['symbol']) for r in rows}) == len(rows) == 400
    for day in sorted({r['day'] for r in rows}) + ['all']:
        group = [r for r in rows if day in (r['day'], 'all')]
        scores = [r['continuation'] for r in group if r['continuation'] is not None and r['gap'] != 0]
        if scores:
            print(day, f'{len(scores)}/{len(group)} scored; continuation {mean(scores)*10000:+.2f} bp; '
                  f'fade {-mean(scores)*10000:+.2f} bp; continuation wins {sum(s>0 for s in scores)}/{len(scores)}')
        else:
            print(day, f'0/{len(group)} scored')
    print(path)


if __name__ == '__main__':
    main()
