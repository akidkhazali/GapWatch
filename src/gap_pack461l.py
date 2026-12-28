"""Offline WMT review packets; no inference or price lookup."""
import json, os, hashlib
from pathlib import Path
from datetime import datetime, timezone
from gap_committee import packet
from gap_verify461n import verification
from gap_fundamental import metrics
from gap_statements import retrieve, SOURCE
from gap_audit461g import load, FILES

TIME='2024-11-19T07:00:00-05:00'


def core(at) -> dict:
    guidance=packet(at)
    statements: dict=retrieve(at)
    revenue=statements['usd_m']['Q3']['Total revenues']
    calc=metrics(at,dict(url=guidance['Q3']['url'],text=f'Q3 FY25 reported total revenues: USD {revenue} million.'))
    return dict(issuer='WMT Q3 FY25',cutoff=at,valuation='FROZEN',verdict='WITHHELD',
        verification=verification(at),guidance_summaries=guidance,calculations=calc,
        Q3_reviewed_markdown={k:path.read_text(encoding='utf8') for k,path in
            [('statements',SOURCE),('drivers',SOURCE.with_name('wmt_growth.md'))]},
        rules='Cite field and passage. Company explanations are attributions. Guidance is not consensus. No external facts.',
        unavailable=['prior holder thesis','consensus','price reaction','valuation bridge'],
        questions=['What drove transaction growth and can it persist?',
                   'Does nine-month cash generation support the earnings story?'])


def combine(data,notes):
    if notes['cutoff']!=data['cutoff'] or notes['quote']!=data['calculations']['Growth']['text']:
        raise ValueError('Draft basis mismatch')
    return dict(data,unverified_drafts=notes['original'])


if __name__=='__main__':
    folder=Path(os.environ['LOCALAPPDATA'])/'GapWatch'/'committee'
    blind=core(TIME)
    assisted=combine(blind,load(folder))
    dest=folder/datetime.now(timezone.utc).strftime('WMT-pack-%Y%m%dT%H%M%S%fZ')
    dest.mkdir()
    hashes={}
    for name,obj in [('blind',blind),('assisted',assisted)]:
        file=dest/(name+'.json')
        file.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
        hashes[name]=hashlib.sha256(file.read_bytes()).hexdigest()
    (dest/'manifest.json').write_text(json.dumps(dict(inputs=FILES,outputs=hashes),indent=2),encoding='utf8')
    print(dest)

