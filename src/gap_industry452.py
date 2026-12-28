"""Walmart US vs Census CB24-184 Table 2, reviewed extracts only."""
import hashlib, json
from pathlib import Path
from gap_vintage import stamp,CUTOFF
from gap_statements import ACCEPTED


def compare(asof='2024-11-19T07:00:00-05:00',text=None):
    if stamp(asof)<stamp(ACCEPTED) or stamp('2024-11-15T08:30:00-05:00')>=stamp(CUTOFF):
        raise ValueError('Outside replay window')
    if text is None:
        text=Path(__file__).with_name('tests').joinpath('fixtures/industry452.txt').read_text(encoding='utf8')
    if hashlib.sha256(text.encode()).hexdigest()!='549c3df981750ba8a01172d91f3f637074d53da9b007d2e3d7bce452b138ecea':
        raise ValueError('Unreviewed evidence')
    rows=text.splitlines()
    company=float(rows[8].split('%')[0].split('|')[-1])
    industry=[float(row.split('|')[-2]) for row in rows[3:6]]
    return dict(period='Aug-Oct 2024 YoY',labels=['Walmart US net sales','Retail','Grocery stores','General merchandise stores'],
                growth_pct=[company]+industry,retail_gap_pp=company-industry[0],
                management_claim=rows[9],share_change=None,committee_eligible=False,
                reason='Seasonally adjusted industry categories do not match segment sales. Table from third-party mirror.',
                sources=[rows[6],rows[0],rows[1]],status='WITHHELD')


if __name__=='__main__':
    print(json.dumps(compare(),indent=2))
