"""Locked two-feature ridge; offline development and guarded formal evaluation."""
from typing import Any
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
from gap_costs import net_return

def prepare(rows):
    """Recompute inputs/target, retaining missingness; timestamps use nanoseconds."""
    complete, missing, seen = [], [], set()
    for row in rows:
        key = (row['day'], row['symbol'])
        if key in seen:
            raise ValueError(f'Duplicate stock-day: {key}')
        seen.add(key)
        try:
            previous = float(row.get('previous_close', row.get('previous_raw_close')))
            split = float(row['split_ratio'])
            volume = float(row.get('volume', row.get('premarket_volume')))
            if not np.isfinite([previous, split, volume]).all() or min(previous, split) <= 0 or volume < 0:
                raise ValueError('invalid price, split or volume')
            quotes = row['quotes']
            if len(quotes) != 4:
                raise ValueError('four snapshots required')
            prices, spreads = [], True
            for i, q in enumerate(quotes):
                cutoff = pd.Timestamp(row['day'] + (' 09:30' if i % 2 == 0 else ' 10:00'), tz='America/New_York')
                stamp = pd.Timestamp(q['quote_time'])
                if stamp.tzinfo is None or not cutoff-pd.Timedelta(minutes=2) <= stamp <= cutoff or (i % 2 == 0 and stamp == cutoff):
                    raise ValueError('ineligible quote timestamp')
                price = float(q['close'])
                if not np.isfinite(price) or price <= 0:
                    raise ValueError('invalid midpoint')
                bid, ask = q.get('bid'), q.get('ask')
                if bid is None or ask is None:
                    spreads = False
                elif not np.isfinite([bid, ask]).all() or not 0 < bid <= ask or not np.isclose(price, (bid+ask)/2, rtol=1e-12):
                    raise ValueError('invalid or mismatched spread')
                prices.append(price)
            opening, later, spy_open, spy_later = prices
            complete.append(dict(day=key[0], symbol=key[1],
                                 x=[opening*split/previous-1, float(np.log1p(volume))],
                                 y=later/opening-spy_later/spy_open, quotes=quotes, spreads=spreads))
        except (KeyError, TypeError, ValueError) as exc:
            missing.append(dict(day=key[0], symbol=key[1], reason=str(exc)))
    return complete, missing


def block_ci(values, *, draws=2000, seed=1729):
    values = np.array([np.nan if v is None else v for v in values], dtype=float)
    valid = np.isfinite(values)
    result: dict[str, Any] = dict(mean=float(values[valid].mean()) if valid.any() else None,
                  ci95=None, block_sessions=5, sessions=int(valid.sum()), draws=draws, seed=seed)
    # Do not bridge missing-session holes or fabricate shorter blocks.
    blocks = [values[i:i+5] for i in range(len(values)-4) if valid[i:i+5].all()]
    if not blocks or not valid.all():
        result['ci_unavailable'] = 'Need at least five consecutive fully scored sessions; no missing sessions'
        return result
    rng = np.random.default_rng(seed)
    samples = [np.concatenate([blocks[j] for j in rng.integers(len(blocks), size=(len(values)+4)//5)])[:len(values)].mean()
               for _ in range(draws)]
    result['ci95'] = np.quantile(samples, [.025, .975]).tolist()
    return result


def evaluate(rows, predictions, days, *, draws=2000) -> dict[str, Any]:
    if len(rows) != len(predictions) or not np.isfinite(predictions).all():
        raise ValueError('Predictions must match complete rows')
    metrics = ('gross', 'gross_net_subset', 'net_0', 'net_2', 'net_5')
    scored = []
    for row, prediction in zip(rows, predictions):
        signs = dict(ridge=int(np.sign(prediction)), continuation=int(np.sign(row['x'][0])),
                     fade=-int(np.sign(row['x'][0])))
        # Common net population across all models, including abstentions.
        net_ok = row['spreads'] or not any(signs.values())
        record: dict[str, Any] = dict(day=row['day'], symbol=row['symbol'], prediction=float(prediction), net_scored=net_ok)
        for model, direction in signs.items():
            gross = direction * row['y']
            record[model] = dict(direction=direction, gross=gross,
                                 gross_net_subset=gross if net_ok else None,
                                 **{f'net_{bp}': net_return(gross, direction, row['quotes'], bp) if net_ok else None
                                    for bp in (0, 2, 5)})
        scored.append(record)
    sessions = []
    for day in sorted(set(days)):
        group = [r for r in scored if r['day'] == day]
        summary: dict[str, Any] = dict(day=day, gross_rows=len(group), net_rows=sum(r['net_scored'] for r in group))
        for model in MODELS:
            summary[model] = {}
            for metric in metrics:
                values = [r[model][metric] for r in group if r[model][metric] is not None]
                summary[model][metric] = float(np.mean(values)) if values else None
            summary[model]['abstentions'] = sum(r[model]['direction'] == 0 for r in group)
        sessions.append(summary)
    cis = {model: {metric: block_ci([s[model][metric] for s in sessions], draws=draws)
                   for metric in metrics} for model in MODELS}
    paired = {metric: {f'ridge_minus_{other}': block_ci([
        s['ridge'][metric]-s[other][metric] if s['ridge'][metric] is not None else None
        for s in sessions], draws=draws) for other in ('continuation', 'fade')} for metric in metrics}
    nnet = sum(r['net_scored'] for r in scored)
    return dict(gross_rows=len(rows), net_rows=nnet, net_missing_rows=len(rows)-nnet,
                sessions=sessions, means={m: {k: v['mean'] for k, v in cs.items()} for m, cs in cis.items()},
                ci=cis, paired_ci=paired, rows=scored, units='return per dollar stock notional',
                primary_slippage_bp_per_fill=2, cost_fills=4)


def sessions(start, end):
    import exchange_calendars as xc
    cal = xc.get_calendar('XNYS', start='2025-11-01', end='2026-12-31')
    return [str(s.date()) for s in cal.sessions_in_range(start, end)]


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def validate_roster(roster, day):
    monday = date.fromisoformat(day) - timedelta(days=date.fromisoformat(day).weekday())
    history = sessions(str(monday-timedelta(days=50)), str(monday-timedelta(days=1)))[-20:]
    ranking = roster['ranking']
    if (roster['week'] != str(monday) or roster['ranking_sessions'] != history or len(ranking) != 100
            or not all(np.isfinite(v) and v > 0 for v in ranking.values())
            or list(ranking) != sorted(ranking, key=lambda s: (-ranking[s], s))):
        raise ValueError('Invalid point-in-time weekly Liquid 100 roster')


def check_development_days(days):
    allowed = set(sessions('2026-11-01', '2026-12-11'))
    if not days or not set(days) <= allowed:
        raise ValueError('Development restricted to November through December 11; gate and final excluded')


def cached_quotes(root, day, symbols):
    key = sha256(','.join(sorted(set(symbols) | {'SPY'})).encode()).hexdigest()[:16]
    return read_json(root / 'sip-strict-2min-with-spreads-v1' / f'{day}-{key}.json')


def verify_gate(root):
    # Recompute the gate from all five completed cache files, never trust a pass boolean.
    if pd.Timestamp.now(tz='America/New_York') < pd.Timestamp('2026-12-18 10:30', tz='America/New_York'):
        raise ValueError('Coverage gate window is not complete')
    roster = read_json(root / 'liquid100-2026-12-14.json')
    validate_roster(roster, '2026-12-14')
    total, details = 0, []
    for day in sessions('2026-12-14', '2026-12-18'):
        snapshots = cached_quotes(root, day, roster['ranking'])
        rows = [dict(day=day, symbol=s, previous_close=1, split_ratio=1, volume=0,
                     quotes=[snapshots[t].get(sym, {}) for sym in (s, 'SPY') for t in ('09:30', '10:00')])
                for s in roster['ranking']]
        valid, missing = prepare(rows)
        missing.extend(dict(day=r['day'], symbol=r['symbol'], reason='gate requires bid/ask at all four snapshots')
                       for r in valid if not r['spreads'])
        valid = [r for r in valid if r['spreads']]
        total += len(valid)
        details.append(dict(day=day, expected=100, joined=len(valid), missing=missing))
    if total < 450 or len(details) != 5:
        raise ValueError(f'Coverage gate failed: {total}/500')
    return dict(expected=500, joined=total, sessions=details)


def arrays(rows):
    if not rows:
        raise ValueError('No complete rows')
    return np.asarray([r['x'] for r in rows]), np.asarray([r['y'] for r in rows])


def save_new(path, result):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:
        json.dump(result, f, indent=2, allow_nan=False)


def formal(root, manifest_path, output, authorized=False) -> dict[str, Any]:
    if not authorized:
        raise ValueError('Must explicitly authorize opening final holdout once')
    gate = verify_gate(root)
    manifest = read_json(manifest_path)
    expected = sessions('2026-01-05', '2026-10-30')
    if manifest.get('schema') != 'gapwatch-model-a-v1' or sorted(manifest.get('days', {})) != expected:
        raise ValueError('Complete 208-session backfill manifest required')
    # These reviewed evidence files must exist; provisional current-membership archives are not accepted.
    for name in ('historical_membership_review', 'ticker_mapping_review'):
        evidence = manifest[name]
        payload = (root / evidence['path']).read_bytes()
        if not payload or sha256(payload).hexdigest() != evidence['sha256']:
            raise ValueError(f'Invalid review evidence: {name}')
    # Check files exist for every session before training, without reading test outcomes.
    for day in expected:
        item = manifest['days'][day]
        if not item.get('pull_complete') or not (root / item['path']).is_file():
            raise ValueError(f'Incomplete backfill: {day}')
        roster = read_json(root / f"liquid100-{date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())}.json")
        validate_roster(roster, day)

    def load(days):
        result = []
        for day in days:
            item = manifest['days'][day]
            from gap_backfill import admit_receipts
            admit_receipts(root, item)
            payload = (root / item['path']).read_bytes()
            if sha256(payload).hexdigest() != item['sha256']:
                raise ValueError(f'Backfill checksum mismatch: {day}')
            rows = json.loads(payload)
            week = date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())
            roster = read_json(root / f'liquid100-{week}.json')
            if len(rows) != 100 or {r['day'] for r in rows} != {day} or {r['symbol'] for r in rows} != set(roster['ranking']):
                raise ValueError(f'Incomplete or mismatched roster rows: {day}')
            result.extend(rows)
        return prepare(result)

    train, train_missing = load(sessions('2026-01-05', '2026-06-30'))
    val, val_missing = load(sessions('2026-07-01', '2026-08-31'))
    model, scores = tune_refit(*arrays(train), *arrays(val))
    # Persist frozen fit before opening test; an exclusive marker also blocks accidental retries.
    marker = root / 'model-a-final-opened.json'
    if Path(output).exists():
        raise ValueError('Output already exists')
    save_new(marker, dict(model=model, validation_mse=scores, manifest_sha256=sha256(Path(manifest_path).read_bytes()).hexdigest()))
    test_days = sessions('2026-09-01', '2026-10-30')
    test, test_missing = load(test_days)
    result = dict(mode='formal-final', gate=gate, model=model, validation_mse=scores,
                  train_rows=len(train), validation_rows=len(val),
                  missing=dict(train=train_missing, validation=val_missing, test=test_missing),
                  evaluation=evaluate(test, predict(model, arrays(test)[0]), test_days))
    save_new(output, result)
    return result


def development(root, output) -> dict[str, Any]:
    """Fixed engineering fit/evaluation only; never select alpha on development."""
    early = read_json(root / 'gap-baseline-development.json')
    late = read_json(root / 'gap-two-rules-development-2026-11-30-to-12-11.json')
    late = [row for group in late for row in group] if late and isinstance(late[0], list) else late
    check_development_days([r['day'] for r in early + late])
    if sorted({r['day'] for r in early}) != sessions('2026-11-23', '2026-11-27') or sorted({r['day'] for r in late}) != sessions('2026-11-30', '2026-12-11'):
        raise ValueError('Unexpected development sessions')
    for source in (early, late):
        for day in sorted({r['day'] for r in source}):
            week = date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())
            roster = read_json(root / f'liquid100-{week}.json')
            validate_roster(roster, day)
            group = [r for r in source if r['day'] == day]
            if len(group) != 100 or {r['symbol'] for r in group} != set(roster['ranking']):
                raise ValueError('Development roster mismatch')
            snapshots = cached_quotes(root, day, roster['ranking'])
            for row in group:
                row['quotes'] = [snapshots[t].get(s, {}) for s in (row['symbol'], 'SPY') for t in ('09:30', '10:00')]
    train, train_missing = prepare(early)
    test, test_missing = prepare(late)
    model = fit_ridge(*arrays(train), alpha=1.)
    result = dict(mode='development-engineering-only', warning='Not formal performance evidence; fixed alpha=1, no tuning',
                  model=model, train_rows=len(train), expected_train_rows=len(early), expected_evaluation_rows=len(late),
                  missing=dict(train=train_missing, evaluation=test_missing),
                  evaluation=evaluate(test, predict(model, arrays(test)[0]), sorted({r['day'] for r in late})))
    save_new(output, result)
    return result


def main():
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(os.environ.get('LOCALAPPDATA', '.')) / 'GapWatch')
    sub = parser.add_subparsers(dest='command', required=True)
    dev = sub.add_parser('development', help='Offline fixed-alpha engineering smoke test only')
    dev.add_argument('--output', type=Path, required=True)
    final = sub.add_parser('formal-final', help='Guarded one-time final evaluation; never backfills')
    final.add_argument('--manifest', type=Path, required=True)
    final.add_argument('--output', type=Path, required=True)
    final.add_argument('--authorize-final-once', action='store_true')
    args = parser.parse_args()
    try:
        result = (development(args.root, args.output) if args.command == 'development' else
                  formal(args.root, args.manifest, args.output, args.authorize_final_once))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f'Model A stopped: {exc}\n')
    print(json.dumps(dict(mode=result['mode'], train_rows=result['train_rows'],
                          gross_rows=result['evaluation']['gross_rows'], net_rows=result['evaluation']['net_rows'],
                          output=str(args.output)), indent=2))


ALPHAS = (.01, .1, 1., 10., 100.)
MODELS = ('ridge', 'continuation', 'fade')


def fit_ridge(x, y, alpha):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 2 or x.shape[1] != 2 or len(x) != len(y) or not len(x):
        raise ValueError('Require nonempty paired two-feature rows')
    if not np.isfinite(x).all() or not np.isfinite(y).all() or alpha not in ALPHAS:
        raise ValueError('Invalid ridge inputs')
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z, intercept = (x - mean) / scale, float(y.mean())
    coef = np.linalg.solve(z.T @ z + alpha * np.eye(2), z.T @ (y - intercept))
    return dict(alpha=alpha, mean=mean.tolist(), scale=scale.tolist(),
                coef=coef.tolist(), intercept=intercept)


def predict(model, x):
    return ((np.asarray(x) - model['mean']) / model['scale']) @ model['coef'] + model['intercept']


def tune_refit(x, y, vx, vy):
    scores = {str(a): float(np.mean((predict(fit_ridge(x, y, a), vx) - vy) ** 2)) for a in ALPHAS}
    if not all(np.isfinite(list(scores.values()))):
        raise ValueError('Empty or invalid validation rows')
    alpha = min(ALPHAS, key=lambda a: (scores[str(a)], -a))
    return fit_ridge(np.concatenate([x, vx]), np.concatenate([y, vy]), alpha), scores


if __name__ == '__main__':
    main()
