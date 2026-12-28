"""Claim-specific ordinal confidence for the pinned B4.6.1e replay."""
import hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from gap_committee import MODEL, request_json
from gap_review461e import validate

BASE = 'WMT-review-20261226T104855316003Z.json'
DIGEST = '8e885a25241584f112b35bde8aa9c9aca4c2eede26c49520e9c8f75ea706f503'
LEVELS = ('low','medium','high')
CLAIMS = ('observation','events','loyalty')
PROMPT = """Walmart US. Only quote is evidence. Reviews are not independent sources.
Assess confidence in the reported transaction growth separately from attribution to
in-store events and loyalty enhancements. No subgroup tests have run. No outside facts,
advice or probabilities. JSON only, exactly seven string keys: quote (copy verbatim),
observation (one word: low/medium/high), events (one word: low/medium/high), loyalty (one word: low/medium/high), event_reason and loyalty_reason
(name unverified assumptions and rival explanations), upgrade (propose a matched
13-week year-over-year transaction growth comparison (not revenue) controlling jointly for event exposure and membership). NEVER write prose in observation; only a rating."""


def snapshot(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Unexpected review')
    parent = json.loads(raw)
    packet = parent['packet'].copy()
    if parent['errors'] or parent['gate'] != 'manual review':
        raise ValueError('Blocked review')
    for role in ('evidence','falsification'):
        note = parent['responses'][role]
        if validate(role,note,packet['quote']):
            raise ValueError('Invalid review')
    e = parent['responses']['evidence']
    packet.update(gaps=[e['event_gap'],e['loyalty_gap']], tests='untested')
    return packet


def ceiling(sources, unresolved, result):
    # Sources are independent direct evidence families, not reviewers.
    if not sources or result == 'weakens':
        return 'low'
    if unresolved or result != 'supports' or len(set(sources)) < 2:
        return 'medium'
    return 'high'


def assess(packet, call=request_json):
    usage, note, effective, error = {}, None, {}, None
    # The pinned review admits only aggregate evidence for either cause.
    basis = {k:dict(sources=[],unresolved=True,result='untested') for k in CLAIMS[1:]}
    limits = {k:ceiling(**v) for k,v in basis.items()}
    try:
        note = call('confidence',PROMPT,json.dumps(packet),usage)
        fields = set(CLAIMS) | {'quote','event_reason','loyalty_reason','upgrade'}
        if (not isinstance(note,dict) or set(note)!=fields or
                not all(isinstance(v,str) and v.strip() and len(v)<=700 for v in note.values()) or
                note['quote'] != packet['quote'] or any(note[k] not in LEVELS for k in CLAIMS)):
            error = 'Invalid fields, citation or confidence'
        elif 'transaction' not in note['upgrade'].casefold():
            error = 'Wrong comparison metric'
        else:
            effective = {k:min(note[k],limits.get(k,'high'),key=LEVELS.index) for k in CLAIMS}
    except json.JSONDecodeError as exc:
        note, error = exc.doc, 'Malformed JSON'
    except Exception as exc:
        error = type(exc).__name__
    return dict(packet=packet,prompt=PROMPT,response=note,basis=basis,limits=limits,
                effective=effective,error=error,usage=usage,status='WITHHELD',
                gate='blocked' if error else 'manual review')


if __name__ == '__main__':
    if sys.argv[1:] != ['--live']:
        sys.exit('Use --live for one billable Venice call')
    folder = Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    raw = (folder/BASE).read_bytes()
    report = assess(snapshot(raw))
    report.update(parent=BASE,sha256=DIGEST,cutoff=json.loads(raw)['cutoff'],model=MODEL)
    path = folder/datetime.now(timezone.utc).strftime('WMT-confidence-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x',encoding='utf8') as out:
        json.dump(report,out,indent=2)
    print(path)
    sys.exit(int(bool(report['error'])))
