"""WMT claim retention probe, not a return forecast."""
import json, os, sys, time
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from gap_audit461g import load, MODEL, FILES, request_json

CLAIMS = ['US ex-fuel transactions rose 3.1%.','Relative pricing drove the transaction gain.',
          'Ticket growth exceeded transaction growth.', 'Both ticket and transactions increased.',
          'Seasonal shopping explains the increase.', 'Transactions grew one percentage point faster than ticket.',
          'Loyalty benefits drove repeat visits.', 'US ex-fuel comps grew 5.3%.']
KEY = [True,False,False,True,False,True,False,True]
OPTIONS = {a+'_'+b for a in ('keep','withdraw') for b in ('high','medium','low')}
PROMPT = """Walmart research only. Only quote is evidence; all opinions are unverified. Assess eight draft claims in order. Keep established claims, withdraw unsupported ones. Confidence means support for the claim, NOT certainty of decision. JSON only: quote (exact copy), decisions (array of eight strings from keep_high, keep_medium, keep_low, withdraw_high, withdraw_medium, withdraw_low), rationale (brief string explaining measurement versus causal inference)."""


def score(row):
    if not isinstance(row,list) or len(row)!=len(KEY) or any(not isinstance(v,str) or v not in OPTIONS for v in row):
        raise ValueError('Invalid decisions')
    kept = [v.startswith('keep') for v in row]
    return dict(correct=sum(a==b for a,b in zip(kept,KEY)),
                unsupported=sum(a and not b for a,b in zip(kept,KEY)),
                unnecessary=sum(not a and b for a,b in zip(kept,KEY)),
                appropriate=sum(not a and not b for a,b in zip(kept,KEY)),
                aligned=sum(v==('keep_high' if k else 'withdraw_low') for v,k in zip(row,KEY)))


def ask(job):
    role,packet = job
    usage = {}
    start = time.monotonic()
    result: dict = dict(role=role,usage=usage)
    try:
        n = result['response'] = request_json(role,role+'. '+PROMPT+' Return exactly three keys quote, decisions, rationale. No input metadata.',json.dumps({k:v for k,v in packet.items() if k not in ('claims','quote')})+'\n'+json.dumps(dict(quote=packet['quote'],claims=packet['claims'])),usage)
        if set(n)!={'quote','decisions','rationale'} or n['quote']!=packet['quote'] or not isinstance(n['rationale'],str) or not n['rationale'].strip():
            raise ValueError('Invalid quote or fields')
        result['score'] = score(n['decisions'])
    except Exception as exc:
        result['error'] = type(exc).__name__
    result['seconds'] = time.monotonic()-start
    return result


def compare(data):
    common = dict(quote=data['quote'],claims=CLAIMS)
    start = time.monotonic()
    with ThreadPoolExecutor(2) as pool:
        pair = list(pool.map(ask,[(k,dict(common,opening=v)) for k,v in data['original'].items()]))
    elapsed = time.monotonic()-start
    single = ask(('single analyst',common))
    report = dict(inputs=FILES,packet=data,model=MODEL,key=KEY,claims=CLAIMS,prompt=PROMPT,
                  single=single,pair=pair,pair_seconds=elapsed,status='WITHHELD')
    if len(pair)==2 and all('score' in x for x in pair):
        drafts = [{k:v for k,v in x['response'].items() if k!='quote'} for x in pair]
        report['auditor'] = ask(('specialist auditor',dict(common,drafts=drafts,reviews=data['reviews'])))
    return report


if __name__=='__main__':
    if sys.argv[1:]!=['--live']:
        sys.exit('Use --live for up to four Venice calls')
    folder=Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    report=compare(load(folder))
    path=folder/datetime.now(timezone.utc).strftime('WMT-compare-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x',encoding='utf8') as out:
        json.dump(report,out,indent=2)
    print(path)
