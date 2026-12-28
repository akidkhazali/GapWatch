"""Deterministic checks on reported growth rates. None means defer to review."""
import re
from decimal import Decimal

NUMBER = r'-?[0-9]{1,9}(?:\.[0-9]{1,9})?'
PACKET = re.compile(
    rf'Q[1-4] FY[0-9]{{2}} revenue grew {NUMBER}% rounded \({NUMBER}%\)\. '
    rf'US ex-fuel 13-week comps rose ({NUMBER})%, transactions ({NUMBER})%, ticket ({NUMBER})%\.')


def growth(current, prior):
    """Percentage change on a positive, like-for-like base."""
    if not all(re.fullmatch(NUMBER, str(x)) for x in (current, prior)):
        raise ValueError('Invalid level')
    now, before = Decimal(str(current)), Decimal(str(prior))
    if before <= 0:
        raise ValueError('Nonpositive baseline')
    return (now-before)*100/before


def check(claim, rates):
    s = claim.casefold().removesuffix('.')
    m = re.fullmatch(rf'us ex-fuel (transactions|ticket|comps) (?:rose|grew) ({NUMBER})%',s)
    if m:
        value = rates[m[1]]
        return value > 0 and value == Decimal(m[2])
    m = re.fullmatch(r'(ticket|transaction) growth exceeded (ticket|transaction) growth',s)
    if m:
        return rates[m[1]] > rates[m[2]]
    if s == 'both ticket and transactions increased':
        return min(rates['ticket'],rates['transactions']) > 0
    m = re.fullmatch(rf'(transactions|ticket) grew (one|{NUMBER}) percentage points? faster than (transactions|ticket)',s)
    if m:
        amount = Decimal('1' if m[2]=='one' else m[2])
        return amount > 0 and rates[m[1]]-rates[m[3]] == amount
    return None


def evaluate(quote, claims):
    match = PACKET.fullmatch(quote)
    if not match:
        raise ValueError('Missing or incompatible growth basis')
    comp, transactions, ticket = map(Decimal,match.groups())
    rates = dict(comps=comp,transaction=transactions,transactions=transactions,ticket=ticket)
    return dict(quote=quote,spread_pp=str(transactions-ticket),
                checks=[check(c,rates) for c in claims])


def enforce(quote, claims, note):
    if note['quote'] != quote:
        raise ValueError('Citation mismatch')
    result = evaluate(quote, claims)
    raw = note['decisions']
    effective = [v if flag is None else ('keep_high' if flag else 'withdraw_low')
                 for v,flag in zip(raw,result['checks'],strict=True)]
    return dict(result,raw=raw,effective=effective)


if __name__ == '__main__':
    import hashlib, json, os
    from pathlib import Path
    from datetime import datetime, timezone
    from gap_compare461h import score, CLAIMS
    folder = Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    parent = 'WMT-compare-20261226T110310119205Z.json'
    raw = (folder/parent).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != 'a602f225d06d03ddb45951e6b55146f08ad16d2dbe0782e672fa404d87833fdc':
        raise ValueError('Unexpected benchmark')
    data = json.loads(raw)
    if data['claims'] != CLAIMS:
        raise ValueError('Changed benchmark')
    rows = []
    for agent in [data['single'],*data['pair'],data['auditor']]:
        row = enforce(data['packet']['quote'],CLAIMS,agent['response'])
        row.update(role=agent['role'],before=score(row['raw']),after=score(row['effective']))
        rows.append(row)
    path = folder/datetime.now(timezone.utc).strftime('WMT-numeric-%Y%m%dT%H%M%S%fZ.json')
    with path.open('x',encoding='utf8') as out:
        json.dump(dict(parent=parent,sha256=digest,claims=CLAIMS,rows=rows,
                       cutoff=data['packet']['cutoff'],status='WITHHELD'),out,indent=2)
    print(path)

