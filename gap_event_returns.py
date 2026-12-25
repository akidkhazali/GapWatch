"""Matched price returns for validated B2.2 endpoints. No I/O."""
from decimal import Decimal
import pandas as pd

WINDOWS = {'overnight': ('C0','preopen_exclusive'),
           'opening': ('preopen_exclusive','morning'),
           'D1': ('C0','D1'), 'D5': ('D1','D5'), 'D20': ('D1','D20')}


def number(value):
    n = Decimal(str(value))
    if not n.is_finite() or n <= 0:
        raise ValueError('invalid price or ratio')
    return n


def price(rows, key, symbol):
    row = rows[key][symbol]
    if key not in ('preopen_exclusive','morning'):
        return number(row['c'])
    bid, ask = number(row['bp']), number(row['ap'])
    if bid > ask:
        raise ValueError('crossed quote')
    return (bid + ask)/2


def stamp(value):
    t = pd.Timestamp(value)
    if t.tzinfo is None:
        raise ValueError('timezone required')
    return t


def factor(events, start, end):
    # Price returns: exclude cash distributions for both legs.
    ratio = Decimal(1)
    for effective, kind, value in events:
        if start < stamp(effective) <= end:
            if kind == 'split':
                ratio *= number(value)
            elif kind != 'cash_dividend':
                raise ValueError('unsupported action')
    return ratio


def calculate(snapshot, available, as_of, actions):
    """Available = later verified ready time per pair. Actions = reviewed lists
    per symbol (effective timestamp, type, new shares per old share or cash).
    An empty list attests no actions. Never infer it from missing data.
    """
    cutoff = stamp(as_of)
    out = {}
    for name, (a,b) in WINDOWS.items():
        try:
            start, end = (stamp(snapshot['clock'][k]) for k in (a,b))
            if not start < end <= cutoff or any(stamp(available[k]) > cutoff for k in (a,b)):
                raise ValueError
        except (KeyError, ValueError, TypeError):
            out[name] = {'status':'pending'}
            continue
        try:
            ratios = {s:factor(actions[s],start,end) for s in ('WMT','SPY')}
        except (KeyError, TypeError, ValueError, ArithmeticError):
            out[name] = {'status':'unverified actions'}
            continue
        try:
            rows = snapshot['selected']
            if not snapshot.get('synthetic', False) or 'raw' in snapshot:
                from gap_event_prices import validate_saved
                for k in (a, b):
                    for symbol in ratios:
                        validate_saved(rows[k][symbol], k, snapshot['clock'][k])
            stock, benchmark = [100*(price(rows,b,s)*ratio/price(rows,a,s)-1)
                                for s,ratio in ratios.items()]
        except (KeyError, TypeError, ValueError, ArithmeticError):
            out[name] = {'status':'invalid endpoint'}
            continue
        out[name] = dict(stock_pct=float(stock), benchmark_pct=float(benchmark),
                         adjusted_pp=float(stock-benchmark))
    return out
