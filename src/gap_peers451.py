"""WMT event replay: reviewed issuer disclosures, not a ranked peer universe."""
import json
from gap_growth import growth
from gap_vintage import stamp, CUTOFF

# Date-only publications must predate the pre-event cutoff day.
PEERS = {
    'COST': ('2024-11-06','warehouse club; US four weeks to Nov 3, gasoline-price and FX impacts excluded',5.8,'https://investor.costco.com/news/news-details/2024/Costco-Wholesale-Corporation-Reports-October-Sales-Results/default.aspx'),
    'KR': ('2024-09-12','grocery; Q2 identical sales excluding fuel, earlier quarter',1.2,'https://ir.kroger.com/news/news-details/2024/Kroger-Reports-Second-Quarter-2024-Results-and-Updates-Full-Year-Identical-Sales-Without-Fuel-Guidance'),
    'TGT': ('2024-11-20','general merchandise; Q3',None,'https://www.sec.gov/Archives/edgar/data/27419/000002741924000177/a2024q3ex-99.htm')}


def benchmark(asof='2024-11-19T07:00:00-05:00'):
    wmt=growth(asof)
    context={}
    excluded={}
    for ticker,(day,basis,value,url) in PEERS.items():
        if day>=stamp(CUTOFF).date().isoformat():
            excluded[ticker]='Not before cutoff day'
        elif value is not None:
            context[ticker]=dict(date=day,basis=basis,pct=value,url=url)
    return dict(wmt_us_pct=wmt['us_comp_pct'],source=wmt['source'],
                basis='13 weeks ended Oct 25 excluding fuel',context=context,excluded=excluded,
                rank=None,reason='Different windows and definitions; archive versions unverified',
                committee_eligible=False,status='WITHHELD')


if __name__=='__main__':
    print(json.dumps(benchmark(),indent=2))
