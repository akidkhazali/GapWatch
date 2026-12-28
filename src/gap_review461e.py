"""Evidence and falsification review of the frozen B4.6.1d pair."""
import hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from gap_committee import request_json, MODEL

BASE = 'WMT-alternatives-20261226T104504932451Z.json'
DIGEST = 'aac37593e125b2083c5f1e5f1b8fe164b216d09154d7d4160849cc1ad9014b80'
FIELDS = {'evidence':'quote events loyalty event_gap loyalty_gap',
          'falsification':'quote event_counter loyalty_counter comparison limitation'}
TASK = {
    'evidence':'Classify events and loyalty separately as DIRECT or INSUFFICIENT for causal attribution. In each gap explain what the aggregate measures versus missing direct evidence.',
    'falsification':'Give a hypothetical observation weakening each prediction, not supporting it. Compare same 13 weeks year over year across matched event vs non-event stores within membership groups and members vs nonmembers within event groups. Explain why weaker evidence is not disproof. No results exist. Flat JSON only, no nested objects. Start each counter string with If and comparison with Compare.'}


def snapshot(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Unexpected alternative report')
    parent = json.loads(raw)
    note = parent['response']
    return dict(quote=parent['packet']['Growth'],
                hypotheses=[note[k]['driver']+': '+note[k]['prediction'] for k in ('first','second')])


def validate(role, note, quote):
    if not isinstance(note,dict) or set(note)!=set(FIELDS[role].split()) or not all(
            isinstance(v,str) and v.strip() and len(v)<=700 for v in note.values()):
        return 'Invalid fields'
    if note['quote'] != quote:
        return 'Invalid citation'
    if role == 'evidence':
        if not note['events'] == note['loyalty'] == 'INSUFFICIENT':
            return 'Aggregate evidence cannot establish attribution'
    elif not all(note[k].startswith('If ') for k in ('event_counter','loyalty_counter')) or not note['comparison'].startswith('Compare '):
        return 'Expected hypothetical observations and proposed comparison'
    elif note['event_counter'].strip().casefold() == note['loyalty_counter'].strip().casefold():
        return 'Repeated counterexample'
    return None


def review(packet, call=request_json):
    errors, responses, usage = {}, {}, {k:{} for k in TASK}
    prompts = {k:task+' Walmart US. Only quote is observed. No outside facts or advice. Return JSON only; copy quote exactly. Exact string keys: '+FIELDS[k] for k,task in TASK.items()}
    with ThreadPoolExecutor(2) as pool:
        jobs = {k:pool.submit(call,k,prompt,json.dumps(packet),usage[k]) for k,prompt in prompts.items()}
        for role, job in jobs.items():
            try:
                responses[role] = job.result()
                issue = validate(role,responses[role],packet['quote'])
                if issue:
                    errors[role] = issue
            except json.JSONDecodeError as exc:
                responses[role] = exc.doc
                errors[role] = 'Malformed JSON'
            except Exception as exc:
                errors[role] = type(exc).__name__
    return dict(packet=packet,prompts=prompts,responses=responses,errors=errors,usage=usage,
                gate='blocked' if errors else 'manual review',status='WITHHELD')


if __name__ == '__main__':
    if sys.argv[1:] != ['--live']:
        sys.exit('Use --live for two billable Venice calls')
    folder = Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    raw = (folder/BASE).read_bytes()
    report = review(snapshot(raw))
    report.update(parent=BASE,sha256=DIGEST,cutoff=json.loads(raw)['cutoff'],model=MODEL)
    path = folder/datetime.now(timezone.utc).strftime('WMT-review-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x',encoding='utf8') as out:
        json.dump(report,out,indent=2)
    print(path)
    sys.exit(int(bool(report['errors'])))
