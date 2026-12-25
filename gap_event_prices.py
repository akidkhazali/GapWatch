"""B2.2 isolated SIP collection. Print coverage only; no returns."""
import json
import math
import os
from pathlib import Path
import pandas as pd
from gap_event_clock import timeline


def positive(v):
    return type(v) in (float, int) and math.isfinite(v) and v > 0


def select(rows, end, strict):
    best = None
    for row in rows:
        t = pd.Timestamp(row['t'])
        if not end - pd.Timedelta(minutes=2) <= t <= end or (strict and t == end):
            continue
        if not all(positive(row.get(k)) for k in ('bp','ap','bs','as')) or row['bp'] > row['ap']:
            continue
        if best is None or t >= pd.Timestamp(best['t']):
            best = row
    return best

SYMS = ('WMT','SPY')


def validate_saved(row, key, checkpoint):
    if not isinstance(row, dict):
        raise ValueError('missing endpoint')
    end = pd.Timestamp(checkpoint)
    if key in ('preopen_exclusive', 'morning'):
        if select([row], end, key == 'preopen_exclusive') is None:
            raise ValueError('invalid quote')
    elif not (pd.Timestamp(row['t']).tz_convert('America/New_York').date() == end.date()
              and all(positive(row.get(k)) for k in ('v','c','l','h'))
              and row['l'] <= row['c'] <= row['h']):
        raise ValueError('invalid daily bar')


def collect(request) -> dict:
    clock = timeline('2024-11-19T06:59:42-05:00')
    raw, selected = {}, {}

    def load(kind, **params):
        params.update(symbols='WMT,SPY', feed='sip', asof='-', limit=10000)
        pages = list(request(kind, params.copy()))
        if not pages or pages[-1]['next_page_token'] or any(kind not in x for x in pages):
            raise ValueError('Incomplete response')
        raw[len(raw)] = dict(endpoint=kind, params=params, pages=pages)
        return {s:[r for page in pages for r in (page[kind] or {}).get(s, [])] for s in SYMS}

    for key in ('preopen_exclusive','morning'):
        t = pd.Timestamp(clock[key])
        strict = key == 'preopen_exclusive'
        rows = load('quotes', start=(t-pd.Timedelta(minutes=2)).isoformat(),
                    end=(t-pd.Timedelta(nanoseconds=int(strict))).isoformat())
        selected[key] = {s:select(rows[s],t,strict) for s in SYMS}
    for key in ('C0','D1','D5','D20'):
        day = clock[key][:10]
        selected[key] = {}
        bars = load('bars', timeframe='1Day', adjustment='raw', start=day+'T00:00:00-05:00', end=day+'T23:59:59-05:00')
        for s, rows in bars.items():
            valid = len(rows)==1 and pd.Timestamp(rows[0]['t']).tz_convert('America/New_York').date().isoformat()==day
            selected[key][s] = rows[0] if valid and positive(rows[0].get('c')) else None
    return dict(clock=clock, raw=raw, selected=selected, paired={k:all(v.values()) for k,v in selected.items()},
                retrieved=pd.Timestamp.now(tz='UTC').isoformat(), status='raw only; actions and historical availability pending')


if __name__ == '__main__':
    from export_archive import request
    data = collect(request)
    root = Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'B2-private'
    root.mkdir(exist_ok=True)
    path = root / pd.Timestamp.now(tz='UTC').strftime('WMT-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x') as out:
        json.dump(data,out,allow_nan=False)
    check = json.loads(path.read_text())
    print(path, check['paired'])

