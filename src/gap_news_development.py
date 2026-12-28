"""Join dated SEC coverage to the locked offline development labels."""
import argparse
from datetime import timedelta
from pathlib import Path

import pandas as pd
from gap_model_a import (cached_quotes, prepare, read_json, save_new, sessions,
                         validate_roster)
from gap_model_b import evaluate

FIT = ('2026-11-23', '2026-11-27', 'gap-baseline-development.json')
SCORE = ('2026-11-30', '2026-12-11', 'gap-two-rules-development-2026-11-30-to-12-11.json')


def join(labels, mapping, coverage):
    rows = []
    counts = dict(eligible_labels=len(labels), joined=0, verified_zero=0,
                  missing_mapping=0, incomplete_coverage=0)
    for row in labels:
        day = row['day']
        cik = mapping.get((day, row['symbol']))
        if cik is None:
            counts['missing_mapping'] += 1
            continue
        record = coverage.get((day, cik), {})
        if record.get('complete') is not True:
            counts['incomplete_coverage'] += 1
            continue
        cutoff = pd.Timestamp(day + ' 09:30', tz='America/New_York')
        start = pd.Timestamp(record['start'])
        if pd.isna(start) or start.tzinfo is None or start >= cutoff or pd.Timestamp(record['cutoff']) != cutoff:
            raise ValueError(f'Invalid coverage window for {day}/{cik}')
        events = {}
        for event in record['events']:
            stamp = pd.Timestamp(event['accepted_at'])
            accession = event['accession']
            if not accession or pd.isna(stamp) or stamp.tzinfo is None or not start <= stamp < cutoff:
                raise ValueError(f'Invalid filing evidence for {day}/{cik}')
            if accession in events and events[accession] != stamp:
                raise ValueError(f'Conflicting acceptance times: {accession}')
            events[accession] = stamp
        counts['joined'] += 1
        counts['verified_zero'] += not events
        rows.append(dict(cik=cik, cutoff=cutoff.isoformat(), target=row['y'],
                         saved_exhibit_count=len(events),
                         minutes_since_latest=float((cutoff-max(events.values())) / pd.Timedelta(minutes=1)) if events else None))
    return rows, counts


def labels(root, spec):
    start, end, filename = spec
    days = sessions(start, end)
    source = read_json(root / filename)
    if source and isinstance(source[0], list):
        source = [row for group in source for row in group]
    if sorted({row['day'] for row in source}) != days:
        raise ValueError('Unexpected development sessions')
    for day in days:
        stamp = pd.Timestamp(day).date()
        week = stamp - timedelta(days=stamp.weekday())
        roster = read_json(root / f'liquid100-{week}.json')
        validate_roster(roster, day)
        group = [row for row in source if row['day'] == day]
        if len(group) != 100 or {row['symbol'] for row in group} != set(roster['ranking']):
            raise ValueError('Development roster mismatch')
        snapshots = cached_quotes(root, day, roster['ranking'])
        for row in group:
            row['quotes'] = [snapshots[t].get(s, {}) for s in (row['symbol'], 'SPY') for t in ('09:30', '10:00')]
    complete, missing = prepare(source)
    return complete, len(missing)


def index(records, fields):
    result = {}
    for row in records:
        key = tuple(row[field] for field in fields)
        if key in result:
            raise ValueError(f'Duplicate manifest key: {key}')
        result[key] = row
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest = read_json(args.manifest)
    mappings = index(manifest['mapping'], ('day', 'symbol'))
    coverage = index(manifest['coverage'], ('day', 'cik'))
    allowed = set(sessions(*FIT[:2]) + sessions(*SCORE[:2]))
    if any(k[0] not in allowed for k in (*mappings, *coverage)):
        raise ValueError('Manifest contains non-development sessions')
    mapping = {k: v['cik'] for k, v in mappings.items()}
    report = {'scope': 'offline development only; filing coverage is supplied by manifest'}
    joined = []
    for name, spec in [('fit', FIT), ('score', SCORE)]:
        eligible, missing = labels(args.root, spec)
        rows, counts = join(eligible, mapping, coverage)
        report[name] = dict(counts, missing_price_labels=missing)
        joined.append(rows)
    report['status'] = 'blocked_missing_joined_rows'
    if all(joined):
        report['result'] = evaluate(*joined)
        report['status'] = 'development_fit_complete'
    save_new(args.output, report)
    print({k: v for k, v in report.items() if k != 'result'})


if __name__ == '__main__':
    main()
