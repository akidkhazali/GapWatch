"""Offline XNYS schedule only. Checkpoint times are not data availability."""
import json
import exchange_calendars as xc
import pandas as pd


def timeline(event):
    stamp = pd.Timestamp(event)
    if stamp.tzinfo is None:
        raise ValueError('Timezone required')
    local = stamp.tz_convert('America/New_York')
    day = local.date()
    schedule = xc.get_calendar('XNYS').schedule
    if not schedule.index[0].date() < day < schedule.index[-1].date():
        raise ValueError('Outside calendar')
    i = int(schedule.open.searchsorted(stamp, side='right'))
    prior = schedule.close.iloc[i-1]
    if stamp <= prior or i+19 >= len(schedule):
        raise ValueError('Regular hours, close boundary or incomplete calendar')
    opening = schedule.open.iloc[i]
    times = dict(C0=prior, event=stamp, preopen_exclusive=opening,
                 morning=opening.tz_convert(local.tz).replace(hour=10, minute=0),
                 D1=schedule.close.iloc[i], D5=schedule.close.iloc[i+4], D20=schedule.close.iloc[i+19])
    return {k: v.tz_convert(local.tz).isoformat() for k,v in times.items()}


if __name__ == '__main__':
    print(json.dumps(timeline('2024-11-19T06:59:42-05:00'), indent=2))
