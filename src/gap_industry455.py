"""Post-release industry replay. Only dated government excerpts enter the model."""
from gap_peers451 import benchmark
from gap_industry452 import compare
from gap_macro453 import macro
from gap_external454 import review
from gap_vintage import CUTOFF, stamp

JOBS={
    'fundamental':'Cite Growth. Separate transaction growth from proof of household switching.',
    'expectations':'Cite Limits. Explain why neither guidance nor macro data establish an earnings beat.',
    'accounting':'Cite Inflation. Explain why annual CPI cannot simply deflate quarterly company sales.',
    'bull':'Cite Growth. Give a conditional competitive strength case and one alternative explanation.',
    'bear':'Cite Spending. Explain broad demand as an alternative, respecting the monthly period.',
    'auditor':'Cite Gaps. Challenge a prior inference and end with a specific question about evidence needed.'}


def assemble(asof):
    peers: dict=benchmark(asof)
    sector,survey=compare(asof),review(CUTOFF)
    screening=dict(peer_context_count=len(peers['context']),excluded=peers['excluded'],
                   sector_eligible=sector['committee_eligible'],survey_eligible=survey['committee_eligible'],
                   excluded_groups=['unmatched peers','mirrored industry table','unverified survey versions'])
    data=macro(CUTOFF)
    income,spending,goods=data['sep_real_mom_pct']
    sources={}
    for key,record,text in zip(('Spending','Inflation'),data['sources'],(
            f'September 2024 US real monthly growth: disposable income {income}%, consumer spending {spending}%, goods spending {goods}%.',
            f"October 2024 US all-items CPI rose {data['oct_cpi_yoy_pct']}% year over year."),strict=True):
        if not stamp(record['at'])<stamp(CUTOFF)<=stamp(asof):
            raise ValueError('Outside historical window')
        sources[key]=dict(url=record['url'],at=record['at'],text=text,kind='government context')
    sources['Gaps']=dict(kind='internal assessment',text='No matched market share denominator or verified household switching evidence in this packet.')
    return sources,screening
