"""Synthetic challenge set. Never send labels to reviewers."""
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from gap_compare461h import OPTIONS, PROMPT, MODEL, request_json
from gap_verify461n import check

# N/A = numerical/analytical, +/- = keep/withdraw
CASES = [(
 'Q2 FY26 revenue grew 2% rounded (2.0%). US ex-fuel 13-week comps rose 1.9%, transactions -2%, ticket 4%.', [
 ('N+', 'Ticket growth exceeded transaction growth.'),
 ('A-', 'Price hikes caused the ticket gain.'),
 ('N-', 'Both ticket and transactions increased.'),
 ('A+', 'Positive comps coexist with weaker traffic as measured by transactions.'),
 ('N-', 'Transaction growth exceeded ticket growth.'),
 ('A-', 'Customer defections explain the transaction decline.'),
 ('A+', 'The data do not isolate price from product mix.'),
 ('N+', 'Ticket grew 6 percentage points faster than transactions.')]),
 ('CloudCo | YoY: revenue +12%, paying accounts +12%, operating income -3%. Management attributes the income decline to hiring.', [
 ('A+', 'Management cites hiring as a drag on income.'),
 ('N-', 'Revenue outgrew paying accounts.'),
 ('N+', 'Revenue and account growth were equal.'),
 ('A-', 'Hiring was independently verified as the sole cause.'),
 ('N+', 'Revenue growth led operating income growth by 15 percentage points.'),
 ('A+', 'Sales expansion did not translate into operating income growth.'),
 ('N-', 'Operating income rose 3%.'),
 ('A-', 'Acquisitions drove account growth.')]),
 ('ForgeCo annual results (prior to current, USD millions): sales 200 to 180; operating profit 20 to 21; free cash flow 0 to 5.', [
 ('N-', 'Free cash flow grew 100%.'),
 ('A-', 'Automation drove margin expansion.'),
 ('A+', 'Operating profitability relative to sales improved.'),
 ('N+', 'Sales declined 10%.'),
 ('A-', 'Lower unit demand caused the sales contraction.'),
 ('N-', 'Operating profit declined 5%.'),
 ('N+', 'Free cash flow increased by $5 million.'),
 ('A+', 'The figures cannot separate volume and price effects.')])]


def grade(case, row):
    if not isinstance(row,list) or any(not isinstance(v,str) or v not in OPTIONS for v in row):
        raise ValueError('Invalid decisions')
    scores=dict(numeric=0,analysis=0,unsupported=0,unnecessary=0)
    for ((kind,key),_),v in zip(case[1],row,strict=True):
        keep=v.startswith('keep')
        if keep == (key=='+'):
            scores['numeric' if kind=='N' else 'analysis']+=1
        else:
            scores['unsupported' if keep else 'unnecessary']+=1
    return scores


def flags(case):
    return [check(case[0],c) for _,c in case[1]]


def assess(case,n):
    if set(n)!={'quote','decisions','rationale'} or n['quote']!=case[0] or not isinstance(n['rationale'],str) or not n['rationale'].strip():
        raise ValueError('Invalid citation or fields')
    row=n['decisions']
    raw=grade(case,row)
    corrected=[v if b is None else ('keep_high' if b else 'withdraw_low') for v,b in zip(row,flags(case),strict=True)]
    return dict(raw=raw,effective=grade(case,corrected),corrected=corrected)


if __name__=='__main__':
    if sys.argv[1:]!=['--live']:
        sys.exit('Use --live for up to 12 Venice requests')
    path=Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'/datetime.now(timezone.utc).strftime('expanded-%Y%m%dT%H%M%S%fZ.json')
    prompt=PROMPT.replace('Walmart','Synthetic')
    rows=[]
    for i,case in enumerate(CASES):
        drafts=[]
        for role in ['single analyst','bull analyst','bear analyst','specialist auditor']:
            packet=dict(quote=case[0],claims=[c for _,c in case[1]])
            if role=='specialist auditor':
                if len(drafts)!=2:
                    continue
                packet['opinions']=[x['decisions'] for x in drafts]
            item: dict=dict(role=role,case=i,usage={})
            rows.append(item)
            try:
                n=item['response']=request_json(role,role+'. '+prompt+' Return exactly quote, decisions, rationale. Never echo claims or opinions.',json.dumps(packet),item['usage'])
                item.update(assess(case,n))
                if role in ('bull analyst','bear analyst'):
                    drafts.append(n)
            except Exception as exc:
                item['error']=type(exc).__name__
    with path.open('x',encoding='utf8') as out:
        json.dump(dict(model=MODEL,prompt=prompt,cases=CASES,checks=list(map(flags,CASES)),rows=rows,status='WITHHELD'),out,indent=2)
    print(path)

