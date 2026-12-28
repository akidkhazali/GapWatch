"""Offline WMT Q3 FY25 revenue bridge. Dollar amounts in millions."""
import hashlib, json, re
from gap_statements import SOURCE, retrieve


def growth(asof='2024-11-19T07:00:00-05:00', drivers=None):
    statement: dict=retrieve(asof)
    current=statement['usd_m']['Q3']
    labels=['Net sales','Membership and other income','Total revenues']
    prior={}
    for line in SOURCE.read_text(encoding='utf8').splitlines()[:11]:
        cells=[v.strip() for v in line.split('|') if v.strip() not in ('','$')]
        if cells and cells[0] in labels:
            prior[cells[0]]=int(cells[2].replace(',',''))
    changes=[current[k]-prior[k] for k in labels]
    if changes[0]+changes[1]!=changes[2]:
        raise ValueError('Revenue bridge mismatch')
    if drivers is None:
        drivers=SOURCE.with_name('wmt_growth.md').read_text(encoding='utf8')
    if hashlib.sha256(drivers.encode()).hexdigest()!='0b7c233f8cffd637ad99e06e7cd944a907a5fafffda4c1501efba5e2df904b0f':
        raise ValueError('Unreviewed growth evidence')
    rows=drivers.splitlines()
    comp,traffic,ticket=[float(row.split('|')[4].strip(' %')) for row in rows[2:5]]
    def rate(prefix):
        return float(rows[0].split(prefix,1)[1].split('%',1)[0])
    reported=rate('billion, up ')
    cc=rate('%, or ')
    digital=rate('Global eCommerce sales grew ')
    ads=rate('Global advertising business3 grew ')
    return dict(us_comp_pct=comp,us_transactions_pct=traffic,us_ticket_pct=ticket,
                us_implied_comp_pct=round(traffic+ticket+traffic*ticket/100,2),
                us_ecommerce_comp_bps_approx=int(rows[5].split('|')[4].strip(' ~bps')),
                global_ecommerce_pct=digital,global_ad_business_pct=ads,
                reported_pct=reported,constant_currency_pct=cc,fx_pp=round(reported-cc,1),
                sales_share_of_increase_pct=round(100*changes[0]/changes[2],2),
                scope='US comps ex fuel, 13 weeks to Oct 25; channels overlap. Ads may reduce costs. Membership not isolated.',source=statement['source'],labels=labels,increase_usd_m=changes,
                yoy_pct=[round(100*x/prior[k],2) for k,x in zip(labels,changes)],
                organic_pct=None,sustainability=None,status='WITHHELD')

if __name__=='__main__':
    print(json.dumps(growth(),indent=2))

