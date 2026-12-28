"""Reviewed pre-event US releases. No retailer-specific causal inference."""
import json,re
from gap_vintage import stamp,CUTOFF


def macro(asof=CUTOFF):
    limit=min(stamp(asof),stamp(CUTOFF))
    out: dict=dict(trade_down=None,status='WITHHELD',sources=[])
    if stamp('2024-10-31T08:30:00-04:00')<limit:
        quote='Real DPI increased 0.1 percent in September and real PCE increased 0.4 percent; goods increased 0.7 percent and services increased 0.2 percent '
        out['sep_real_mom_pct']=[float(x) for x in re.findall(r'increased ([0-9.]+) percent',quote)[:3]]
        out['labels']=['Disposable income','Consumer spending','Goods spending']
        out['sources'].append(dict(url='https://bea.gov/sites/default/files/2024-10/pi0924.pdf',quote=quote,at='2024-10-31T08:30:00-04:00'))
    if stamp('2024-11-13T08:30:00-05:00')<limit:
        quote='Over the last 12 months, the all items index increased 2.6 percent before seasonal adjustment.'
        out['oct_cpi_yoy_pct']=float(quote.split('increased ')[1].split()[0])
        out['sources'].append(dict(url='https://www.bls.gov/news.release/archives/cpi_11132024.htm',quote=quote,at='2024-11-13T08:30:00-05:00'))
    return out


if __name__=='__main__':
    print(json.dumps(macro(),indent=2))
