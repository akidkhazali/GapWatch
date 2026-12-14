"""Apply quoted spreads and per-fill slippage to the November development run."""
import json
from statistics import mean


def net_return(gross, direction, quotes, slippage_bp):
    if direction == 0:
        return gross
    if len(quotes) != 4:
        return None
    cost = 4 * slippage_bp / 10_000
    for quote in quotes:
        bid, ask = quote.get('bid'), quote.get('ask')
        if bid is None or ask is None or not 0 < bid <= ask:
            return None
        cost += (ask - bid) / (ask + bid)
    return gross - cost


def main():
    from audit_midpoints import ROOT, collect
    from gap_baseline import measure

    days = ('2026-11-23', '2026-11-24', '2026-11-25', '2026-11-27')
    inputs = json.loads((ROOT / 'gap-baseline-development.json').read_text())
    assert len({(r['day'], r['symbol']) for r in inputs}) == len(inputs) == 400
    results = []
    for day in days:
        rows = [r for r in inputs if r['day'] == day]
        assert len(rows) == 100
        snapshots = collect(day, {r['symbol'] for r in rows}, with_spreads=True)
        for row in rows:
            quotes = [snapshots[t].get(s, {}) for s in (row['symbol'], 'SPY') for t in ('09:30', '10:00')]
            score = measure(row['previous_raw_close'], row['split_ratio'], *(q.get('close') for q in quotes))
            result = dict(day=day, symbol=row['symbol'], **score, quotes=quotes)
            for rule in ('continuation', 'fade'):
                gross = score[rule]
                result[rule + '_net'] = {str(bp): net_return(gross, score['gap'], quotes, bp)
                                         if gross is not None else None for bp in (0, 2, 5)}
            results.append(result)
    path = ROOT / 'gap-cost-development.json'
    path.write_text(json.dumps(results, indent=2), encoding='utf8')
    for group in (*days, 'All'):
        rows = [r for r in results if group in (r['day'], 'All')]
        for rule in ('continuation', 'fade'):
            gross = [r for r in rows if r[rule] is not None]
            paired = [r for r in gross if r[rule + '_net']['2'] is not None]
            def bp(values):
                return f'{mean(values)*10000:+.2f}' if values else 'n/a'
            print(group, rule, f'gross {len(gross)}/{len(rows)} {bp([r[rule] for r in gross])} bp;',
                  f'paired {len(paired)} gross {bp([r[rule] for r in paired])} bp;',
                  'net (0/2/5 bp per fill)', '/'.join(bp([r[rule + '_net'][k] for r in paired]) for k in ('0', '2', '5')))
    print(path)


if __name__ == '__main__':
    main()
