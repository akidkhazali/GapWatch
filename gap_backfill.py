"""Resumable offline dataset preparation. Historical execution stays gate-locked."""
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import uuid
from contextlib import contextmanager
from typing import Any


@contextmanager
def writer_lock(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / '.writer.lock'
    with path.open('x', encoding='utf8') as handle:
        import os
        handle.write(str(os.getpid()))
    try:
        yield
    finally:
        path.unlink()


def completed_request(request, endpoint, params):
    pages = []
    tokens = set()
    for page in request(endpoint, dict(params)):
        if not isinstance(page, dict) or endpoint not in page:
            raise ValueError('Malformed provider page')
        token = page.get('next_page_token')
        if token and token in tokens:
            raise ValueError('Repeated pagination token')
        if token:
            tokens.add(token)
        pages.append(page)
    if not pages or pages[-1].get('next_page_token'):
        raise ValueError('Pagination did not reach terminal page')
    return pages, dict(endpoint=endpoint, params=params, pages=len(pages), terminal_page=True,
                       payload_sha256=sha256(json.dumps(pages, sort_keys=True).encode()).hexdigest())

import gap_model_a as model


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        temp.write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf8')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def collect_batch(destination, days, source, *, batch_size=2) -> dict[str, Any]:
    with writer_lock(destination):
        return _collect_batch(destination, days, source, batch_size=batch_size)


def _collect_batch(destination, days, source, *, batch_size=2) -> dict[str, Any]:
    """Checkpoint each completed source transaction; failures never mean absent quotes.

    source returns rows only after every upstream request/page completes. Existing
    source attestations are not upgraded into independently verified history.
    Single writer per destination; source must not mutate verified source files.
    """
    if not 1 <= batch_size <= 20 or len(days) != len(set(days)):
        raise ValueError('Unique days and batch size 1..20 required')
    destination = Path(destination)
    index = destination / 'manifest.json'
    manifest: dict[str, Any] = model.read_json(index) if index.exists() else dict(schema='gapwatch-model-a-v1', days={})
    attempted = skipped = 0
    for day in days:
        date.fromisoformat(day)
        entry = manifest['days'].get(day, {})
        path = destination / entry.get('path', f'{day}.json')
        if entry.get('status') == 'complete' and path.is_file() and digest(path) == entry.get('sha256'):
            skipped += 1
            continue
        if attempted >= batch_size:
            continue
        attempted += 1
        try:
            payload = source(day)
            relative = payload.get('path', f'{day}.json')
            path = destination / relative
            atomic_json(path, payload['rows'])
            manifest['days'][day] = dict(path=relative, sha256=digest(path), pull_complete=True,
                status='complete', sources=payload['sources'], provenance=payload['provenance'])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            manifest['days'][day] = dict(status='incomplete', pull_complete=False,
                                         error_type=type(exc).__name__)
        atomic_json(index, manifest)
    manifest['skipped_verified'] = skipped
    manifest['attempted'] = attempted
    atomic_json(index, manifest)
    return manifest


def validate_day(day, rows, roster, *, evidence=None) -> dict[str, Any]:
    model.validate_roster(roster, day)
    if evidence is not None:
        from statistics import median
        import math
        members = evidence['members']
        totals = evidence['totals']
        if (evidence.get('kind') != 'point-in-time-source-evidence'
                or not evidence.get('source_reference')
                or not evidence['effective_from'] <= roster['week'] <= day <= evidence['effective_to']
                or len(members) != len(set(members)) or len(members) < 100
                or set(evidence['ticker_mapping']) != set(members)
                or not all(isinstance(v, str) and v for v in evidence['ticker_mapping'].values())
                or set(totals) != set(roster['ranking_sessions'])
                or any(set(t) != set(members) for t in totals.values())
                or any(not math.isfinite(v) or v < 0 for t in totals.values() for v in t.values())):
            raise ValueError('Incomplete or invalid point-in-time source evidence')
        scores = {s: median(totals[d][s] for d in roster['ranking_sessions']) for s in members}
        top = sorted(members, key=lambda s: (-scores[s], s))[:100]
        if list(roster['ranking']) != top or any(roster['ranking'][s] != scores[s] for s in top):
            raise ValueError('Ranking disagrees with prior20 source totals')
    if (len(rows) != 100 or {r['day'] for r in rows} != {day}
            or {r['symbol'] for r in rows} != set(roster['ranking'])):
        raise ValueError('Daily rows must exactly match weekly roster, including missing observations')
    previous = model.sessions(str(date.fromisoformat(day)-timedelta(days=10)), day)[-2]
    good, missing = model.prepare(rows)
    by_symbol = {r['symbol']: r for r in rows}
    eligible = []
    for row in good:
        reason = ('invalid previous session' if by_symbol[row['symbol']].get('previous_session') != previous
                  else 'all four bid/ask pairs required' if not row['spreads'] else None)
        if reason:
            missing.append(dict(day=day, symbol=row['symbol'], reason=reason))
        else:
            eligible.append(row)
    # Cache shape/ordering alone does not prove historical membership or ranking inputs.
    issues = ['membership_evidence_missing', 'ticker_mapping_evidence_missing',
              'ranking_source_totals_not_recomputed', 'split_and_volume_source_attestation_only']
    if evidence is not None:
        issues = ['source_evidence_is_attested_not_independently_verified', 'split_and_volume_source_attestation_only']
    return dict(day=day, expected=100, eligible=len(eligible), missing=missing,
                ranking_recomputed=evidence is not None,
                historical_provenance_verified=False, provenance_issues=issues)


def development_days():
    return model.sessions('2026-11-23', '2026-12-11')


def development_source(root, day):
    if day not in development_days():
        raise ValueError('Only explicitly permitted development sessions may be read')
    root = Path(root)
    name = ('gap-baseline-development.json' if day <= '2026-11-27'
            else 'gap-two-rules-development-2026-11-30-to-12-11.json')
    source = root / name
    payload = model.read_json(source)
    if payload and isinstance(payload[0], list):
        payload = [r for group in payload for r in group]
    if not {r['day'] for r in payload} <= set(development_days()):
        raise ValueError('Unexpected source dates')
    rows = [r for r in payload if r['day'] == day]
    week = date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())
    roster_path = root / f'liquid100-{week}.json'
    roster = model.read_json(roster_path)
    model.validate_roster(roster, day)
    key = sha256(','.join(sorted(set(roster['ranking']) | {'SPY'})).encode()).hexdigest()[:16]
    quote_path = root / 'sip-strict-2min-with-spreads-v1' / f'{day}-{key}.json'
    quotes = model.read_json(quote_path)  # Intentionally no collector/network fallback.
    if any(not isinstance(quotes.get(t), dict) for t in ('09:30', '10:00')):
        raise ValueError('Incomplete quote cache')
    for row in rows:
        row['quotes'] = [quotes[t].get(s, {}) for s in (row['symbol'], 'SPY') for t in ('09:30', '10:00')]
        if 'previous_session' not in row:
            row['previous_session'] = model.sessions(str(date.fromisoformat(day)-timedelta(days=10)), day)[-2]
            row['previous_session_provenance'] = 'calendar-derived; source bar date not independently verified'
    validate_day(day, rows, roster)
    return dict(rows=rows, sources=[dict(path=str(p), sha256=digest(p)) for p in (source, roster_path, quote_path)],
                provenance='legacy completed-cache attestation; not independent historical provenance')


def development(root, destination, *, batch_size=2, handoff=False):
    root, destination = Path(root), Path(destination)
    days = development_days()
    manifest = collect_batch(destination, days, lambda d: development_source(root, d), batch_size=batch_size)
    reports, rows = [], []
    for day in days:
        item = manifest['days'].get(day, {})
        if item.get('status') != 'complete':
            continue
        path = destination / item['path']
        if digest(path) != item['sha256']:
            raise ValueError('Checkpoint digest mismatch')
        group = model.read_json(path)
        week = date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())
        reports.append(validate_day(day, group, model.read_json(root / f'liquid100-{week}.json')))
        rows.extend(group)
    report = dict(mode='offline-development-only', sessions=reports,
                  complete_sessions=len(reports), expected_sessions=len(days),
                  eligible=sum(r['eligible'] for r in reports),
                  historical_provenance_verified=False,
                  warning='Legacy cache completion is an attestation, not proof of every provider page')
    model.save_new(destination / ('validation-'+uuid.uuid4().hex+'.json'), report)
    if handoff:
        if len(reports) != len(days):
            raise ValueError('Handoff blocked: incomplete sessions; resume collection first')
        excluded = {(m['day'], m['symbol']) for r in reports for m in r['missing']}
        train, _ = model.prepare([r for r in rows if r['day'] <= '2026-11-27' and (r['day'], r['symbol']) not in excluded])
        test, _ = model.prepare([r for r in rows if r['day'] >= '2026-11-30' and (r['day'], r['symbol']) not in excluded])
        fitted = model.fit_ridge(*model.arrays(train), alpha=1.)
        result = dict(mode='development-engineering-only', warning='Fixed alpha 1; not formal performance evidence',
                      model=fitted, train_rows=len(train), validation=report,
                      evaluation=model.evaluate(test, model.predict(fitted, model.arrays(test)[0]), days[4:]))
        output = destination / ('model-a-handoff-'+uuid.uuid4().hex+'.json')
        model.save_new(output, result)
        report['handoff'] = str(output)
        report['train_rows'] = len(train)
        report['evaluation_rows'] = len(test)
    return dict(report=report, attempted=manifest['attempted'], skipped_verified=manifest['skipped_verified'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['development', 'historical'])
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=2)
    parser.add_argument('--handoff', action='store_true')
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--days', nargs='+')
    args = parser.parse_args()
    try:
        if args.command == 'historical':
            result = historical(args.root, args.destination, args.days or [], evidence_path=args.evidence, batch_size=args.batch_size)
            print(json.dumps(dict(attempted=result['attempted'], skipped_verified=result['skipped_verified'])))
        else:
            result = development(args.root, args.destination, batch_size=args.batch_size, handoff=args.handoff)
            print(json.dumps({k: v for k, v in result.items() if k != 'report'} | {
                k: v for k, v in result['report'].items() if k != 'sessions'}, indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f'Preparation stopped: {exc}\n')


def admit_receipts(root, item):
    receipts = item.get('sources', [])
    if not receipts or any(not p.get('terminal_page') or p.get('pages',0)<1 for p in receipts):
        raise ValueError('Complete terminal provider receipts required')
    partition = Path(item['path']).parent
    for receipt in receipts:
        pages = model.read_json(Path(root)/partition/'source-pages'/f"{receipt['payload_sha256']}.json")
        if (len(pages)!=receipt['pages'] or pages[-1].get('next_page_token')
                or sha256(json.dumps(pages,sort_keys=True).encode()).hexdigest()!=receipt['payload_sha256']):
            raise ValueError('Provider receipt integrity failed')


def provider_day(destination, day, roster, request) -> dict[str, Any]:
    """Fully consume provider pagination before publishing any stock-day rows."""
    import pandas as pd
    from coverage_pilot import midpoint
    model.validate_roster(roster, day)
    start = pd.Timestamp(day, tz='America/New_York')
    previous = model.sessions(str(date.fromisoformat(day)-timedelta(days=10)), day)[-2]
    proof = []
    def pull(endpoint, symbols, begin, end, **extra):
        merged = {}
        for offset in range(0, len(symbols), 100):
            params = dict(symbols=','.join(symbols[offset:offset+100]), feed='sip', asof='-', limit=10000,
                          start=begin.isoformat(), end=end.isoformat(), **extra)
            pages, receipt = completed_request(request, endpoint, params)
            proof.append(receipt)
            # Persist exact pages as independent provenance, including terminal tokens.
            atomic_json(Path(destination)/'source-pages'/f"{receipt['payload_sha256']}.json", pages)
            for page in pages:
                for symbol, values in (page[endpoint] or {}).items():
                    merged.setdefault(symbol, []).extend(values)
        return merged
    symbols = sorted(roster['ranking'])
    p0 = pd.Timestamp(previous, tz='America/New_York')
    prior_end = p0 + pd.DateOffset(days=1) - pd.Timedelta(seconds=1)
    raw = pull('bars', symbols, p0, prior_end, timeframe='1Day', adjustment='raw')
    adjusted = pull('bars', symbols, p0, prior_end, timeframe='1Day', adjustment='split')
    pm = pull('bars', symbols, start+pd.Timedelta(hours=4), start+pd.Timedelta(hours=9,minutes=30), timeframe='5Min', adjustment='raw')
    pm_adj = pull('bars', symbols, start+pd.Timedelta(hours=4), start+pd.Timedelta(hours=9,minutes=30), timeframe='5Min', adjustment='split')
    snapshots = []
    for hour, minute in ((9,30),(10,0)):
        end = start+pd.Timedelta(hours=hour,minutes=minute)
        values = pull('quotes', sorted(set(symbols)|{'SPY'}), end-pd.Timedelta(minutes=2), end)
        snapshots.append({s:midpoint(q,end.isoformat(),strict=hour==9) or {} for s,q in values.items()})
    rows = []
    for symbol in symbols:
        r = [v for v in raw.get(symbol,[]) if pd.Timestamp(v['t']).tz_convert('America/New_York').date().isoformat()==previous]
        a = [v for v in adjusted.get(symbol,[]) if pd.Timestamp(v['t']).tz_convert('America/New_York').date().isoformat()==previous]
        bars = {v['t']:v for v in pm.get(symbol,[]) if start+pd.Timedelta(hours=4)<=pd.Timestamp(v['t'])<start+pd.Timedelta(hours=9,minutes=30)}
        adjusted_bars = {v['t']:v for v in pm_adj.get(symbol,[])}
        common = sorted(bars.keys() & adjusted_bars.keys())
        factor = None
        if len(r)==len(a)==1 and r[0]['c']>0 and a[0]['c']>0 and common:
            factors = [(adjusted_bars[t]['c']/bars[t]['c'])/(a[0]['c']/r[0]['c']) for t in common if bars[t]['c']>0]
            if factors and all(abs(f-factors[0])<=1e-8*abs(factors[0]) for f in factors):
                factor = factors[-1]
        rows.append(dict(day=day,symbol=symbol,previous_session=previous,
                         previous_raw_close=r[0]['c'] if len(r)==1 else None, split_ratio=factor,
                         premarket_volume=sum(v['v'] for v in bars.values()),
                         quotes=[q.get(s,{}) for s in (symbol,'SPY') for q in snapshots]))
    validate_day(day, rows, roster)
    return dict(rows=rows,sources=proof,provenance='provider-terminal-pages; raw/split ratios cross-checked across common premarket bars')


def mapped_provider_request(request, mapping, dated_overrides):
    """Route session-local requests using exchange-date aliases, retaining roster keys."""
    from zoneinfo import ZoneInfo
    from datetime import datetime

    def wrapped(endpoint, params):
        session = datetime.fromisoformat(params['start']).astimezone(ZoneInfo('America/New_York')).date().isoformat()
        overrides = dated_overrides.get(session, {})
        if not set(overrides) <= set(mapping):
            raise ValueError('Unknown canonical symbol in dated ticker mapping')
        effective = {**mapping, **overrides}
        if (any(not isinstance(v, str) or not v or ',' in v for v in effective.values())
                or len(set(effective.values())) != len(effective) or 'SPY' in effective.values()):
            raise ValueError('Ambiguous ticker mapping')
        symbols = params['symbols'].split(',')
        reverse = {effective.get(s, s): s for s in symbols}
        if len(reverse) != len(symbols):
            raise ValueError('Ambiguous requested ticker mapping')
        for page in request(endpoint, {**params, 'symbols': ','.join(reverse)}):
            values = page[endpoint] or {}
            if not set(values) <= set(reverse):
                raise ValueError('Provider returned an unrequested ticker')
            yield {**page, endpoint: {reverse[s]: v for s, v in values.items()}}

    return wrapped


def historical(root, destination, days, *, evidence_path=None, batch_size=2):
    gate: Any = model.verify_gate(root)
    if gate.get('expected') != 500 or gate.get('joined',0)<450:
        raise ValueError('Full 450/500 gate required')
    with writer_lock(destination):
        return _historical(root, destination, days, evidence_path=evidence_path, batch_size=batch_size)


def _historical(root, destination, days, *, evidence_path=None, batch_size=2):
    gate: Any = model.verify_gate(root)  # Before evidence, historical inputs, provider import or writes.
    if gate.get('expected') != 500 or gate.get('joined',0) < 450:
        raise ValueError('Full 450/500 gate required')
    if evidence_path is None:
        raise ValueError('Reviewed point-in-time evidence manifest required')
    evidence = model.read_json(evidence_path)
    if evidence.get('schema') != 'gapwatch-historical-evidence-v1':
        raise ValueError('Invalid historical evidence schema')
    allowed = model.sessions('2026-01-05','2026-10-30')
    if not days or not set(days)<=set(allowed):
        raise ValueError('Explicit historical session batch required')
    for name in ('historical_membership_review','ticker_mapping_review'):
        ref = evidence.get(name)
        if ref is None:
            raise ValueError('Mandatory review evidence missing')
        if ref is not None:
            original = Path(evidence_path).parent/ref['path']
            if digest(original)!=ref['sha256'] or not original.read_bytes():
                raise ValueError('Invalid review evidence digest')
    for day in days:
        week = str(date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday()))
        item = evidence['weeks'][week]
        validate_day(day,[dict(day=day,symbol=s) for s in item['roster']['ranking']],item['roster'],evidence=item['evidence'])
    from export_archive import request
    destination = Path(destination)
    if (destination/'manifest.json').exists():
        prior = model.read_json(destination/'manifest.json')
        if prior.get('preparation_evidence_sha256') != digest(evidence_path):
            raise ValueError('Frozen evidence changed')
    else:
        atomic_json(destination/'manifest.json', dict(schema='gapwatch-model-a-v1', days={}, preparation_evidence_sha256=digest(evidence_path)))
    def source(day):
        week = str(date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday()))
        item = evidence['weeks'][week]
        roster = item['roster']
        # Check point-in-time candidate totals before making any provider request.
        dummy = [dict(day=day,symbol=s) for s in roster['ranking']]
        validate_day(day,dummy,roster,evidence=item['evidence'])
        partition = 'protected-final' if day >= '2026-09-01' else 'development-fit'
        mapping = item['evidence']['ticker_mapping']
        mapped_request = mapped_provider_request(
            request, mapping, item['evidence'].get('ticker_mapping_by_session', {}))
        result = provider_day(destination/partition,day,roster,mapped_request)
        result['path'] = f'{partition}/{day}.json'
        roster_path = destination/f'liquid100-{week}.json'
        if roster_path.exists() and model.read_json(roster_path)!=roster:
            raise ValueError('Frozen historical roster differs')
        if not roster_path.exists():
            model.save_new(roster_path,roster)
        return result
    result = _collect_batch(destination,days,source,batch_size=batch_size)
    # Reviews remain explicit human attestations; do not manufacture them.
    if True:
        result = model.read_json(destination/'manifest.json')
        for name in ('historical_membership_review','ticker_mapping_review'):
            ref = evidence.get(name)
            if ref is not None:
                original = Path(evidence_path).parent/ref['path']
                if digest(original)!=ref['sha256'] or not original.read_bytes():
                    raise ValueError('Invalid review evidence digest')
                target = destination/(name+'.txt')
                if target.exists() and digest(target)!=ref['sha256']:
                    raise ValueError('Review evidence changed')
                if not target.exists():
                    target.write_bytes(original.read_bytes())
                result[name]=dict(path=target.name,sha256=digest(target))
        result['preparation_evidence_sha256']=digest(evidence_path)
        atomic_json(destination/'manifest.json',result)
    return result


if __name__ == '__main__':
    main()
