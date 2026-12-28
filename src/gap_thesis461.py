"""Independent opening cases, pinned to the B4.5.5 Walmart replay."""
import hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from gap_committee import request_json, MODEL

BASE = 'WMT-20261226T100611691267Z.json'
DIGEST = '413b2b50878824c1384bf58c0b7980ff59cb953cfc5aecb20fcc4fc433e48ac7'
FIELDS = 'quote thesis mechanism assumption alternative falsifier confidence rationale'.split()


def check(note, quote):
    if not isinstance(note, dict) or set(note) != set(FIELDS) or not all(
            isinstance(v, str) and v.strip() and len(v)<=500 for v in note.values()):
        raise ValueError('Malformed opening')
    if note['quote'] != quote or note['confidence'] not in ('low','medium','high'):
        raise ValueError('Invalid Growth citation or confidence')
    rival = note['alternative'].strip().casefold()
    if any(rival == note[k].strip().casefold() for k in ('mechanism','thesis')):
        raise ValueError('Repeated explanation')
    return note


def assess(role, note, quote):
    if not isinstance(note, dict) or set(note) != set(FIELDS) | {'driver','rival','metric'}:
        raise ValueError('Invalid opening fields')
    check({k:note[k] for k in FIELDS}, quote)
    expected = {'bull':('durable','temporary','below'),
                'bear':('temporary','durable','above')}[role]
    if (note['driver'],note['rival'],note['falsifier']) != expected:
        raise ValueError(f'{role}: inconsistent driver, rival or test direction')
    if note['metric'] not in ('retention','transaction growth','visit frequency'):
        raise ValueError('Unsupported comparison')
    return dict(observation=quote, hypotheses=note, effective_confidence='low',
                reason='No matched peer or household evidence in this replay',
                challenge=f"Walmart {note['metric']} {note['falsifier']} matched peers in each of the next four quarters",
                prose_review='required')


CAUSES = {
    'durable': {
        'price advantage': 'A sustained price advantage could lead households to move recurring purchases to Walmart, raising transactions.',
        'convenience': 'Persistent convenience could make Walmart the routine choice for errands, raising transactions.'},
    'temporary': {
        'seasonal demand': 'An unusually strong seasonal need could trigger extra shopping trips that fade after the season.',
        'purchase timing': 'An incentive to buy early could pull future trips into this quarter without lasting gains.'}}


def chain(kind, cause):
    if not isinstance(cause,str) or cause not in CAUSES[kind]:
        raise ValueError('Unsupported or inconsistent causal driver')
    return CAUSES[kind][cause]


def main():
    folder = Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    raw = (folder/BASE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Unexpected committee snapshot')
    base = json.loads(raw)
    packet = {k:base['sources'][k]['text'] for k in ('Growth','Gaps','Spending')}
    usage, openings, attempts = {}, {}, {}
    for role, own, other in [('bull','durable','temporary'),('bear','temporary','durable')]:
        prompt = f"""Walmart FY25 {role}. Only Growth is fact. No advice or outside facts.
JSON only, exact string keys quote, thesis, mechanism, assumption, alternative, confidence, rationale, metric.
quote: copy Growth verbatim. mechanism: exact label from {list(CAUSES[own])}.
alternative: exact label from {list(CAUSES[other])}. No prose in either label.
thesis: conditionally explain how your selected {own} mechanism could raise transactions.
assumption: unverified premise. confidence: low/medium/high. rationale: evidence gaps.
metric: retention, transaction growth or visit frequency."""
        audit = attempts[role] = dict(prompt=prompt)
        try:
            result = request_json(role,prompt,json.dumps(packet),usage)
            audit['response'] = result
            if not isinstance(result,dict) or set(result) != set(FIELDS)-{'falsifier'} | {'metric'}:
                raise ValueError('Unexpected fields')
            note = dict(result,driver=own,rival=other,
                        mechanism=chain(own,result['mechanism']),
                        alternative=chain(other,result['alternative']),
                        falsifier='below' if role=='bull' else 'above')
            opening = assess(role,note,packet['Growth'])
            opening['hypotheses'].pop('falsifier')
            opening['challenge_origin'] = 'policy, not analyst'
            opening['chain_origin'] = 'analyst selection, policy wording'
            openings[role] = opening
        except json.JSONDecodeError as exc:
            audit.update(error='Malformed JSON', raw=exc.doc)
        except Exception as exc:
            audit['error'] = str(exc) if type(exc) is ValueError else type(exc).__name__
    report = dict(parent=BASE,sha256=DIGEST,cutoff=base['cutoff'],model=MODEL,usage=usage,
                  attempts=attempts,gate='review' if len(openings)==2 else 'rejected',
                  packet=packet,openings=openings,status='WITHHELD')
    path = folder/datetime.now(timezone.utc).strftime('WMT-opening-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x',encoding='utf8') as out:
        json.dump(report,out,indent=2)
    print(path)
    if report["gate"] == "rejected":
        sys.exit(1)


if __name__ == '__main__':
    if sys.argv[1:] != ['--live']:
        sys.exit('Use --live for two billable Venice calls')
    main()
