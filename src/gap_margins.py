"""Walmart reported Q3 FY24 to FY25, reviewed exhibit only."""
import json
from gap_statements import SOURCE, retrieve


def margins(asof='2024-11-19T07:00:00-05:00'):
    text=SOURCE.read_text(encoding='utf8')
    evidence=retrieve(asof,text)
    rows=text.splitlines()
    periods=[]
    for col in (1,0):
        values=[]
        for i in (8,9,10,12,13,14):
            amounts=[v.strip() for v in rows[i].split('|')[2:] if v.strip() not in ('','$')]
            values.append(int(amounts[col].replace(',','')))
        sales,other,revenue,cost,expense,profit=values
        gross=sales-cost
        if sales+other!=revenue or gross+other-expense!=profit:
            raise ValueError('Income statement does not reconcile')
        periods.append(dict(revenue=revenue,profit=profit,expense=expense,
                            bridge=[gross,other,-expense,profit],
                            gross_margin=gross/sales,operating_margin=profit/revenue,
                            expense_ratio=expense/revenue))
    old,new=periods
    result=dict(source=evidence['source'],periods=['Q3 FY24','Q3 FY25'],
                bridge_labels=['gross profit','membership and other','negative expense','operating income'],
                bridge_usd_m=[b-a for a,b in zip(old['bridge'],new['bridge'])],status='WITHHELD')
    for key in ('gross_margin','operating_margin','expense_ratio'):
        result[key+'_pct']=[round(p[key]*100,2) for p in periods]
        result[key+'_bps']=round((new[key]-old[key])*10000,2)
    for key in ('revenue','profit','expense'):
        result[key+'_growth_pct']=round(100*(new[key]/old[key]-1),2)
    return result


if __name__=='__main__':
    print(json.dumps(margins(),indent=2))
