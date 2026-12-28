"""WMT FY25 Q3 reviewed exhibit. USD millions; October snapshots vs nine-month flows."""
import json
from gap_statements import SOURCE, retrieve


def cash(asof='2024-11-19T07:00:00-05:00'):
    text=SOURCE.read_text(encoding='utf8')
    evidence=retrieve(asof,text)  # pins the exact line and column layout
    lines=text.splitlines()

    def value(line,col):
        cells=[x.strip() for x in lines[line-1].split('|')[2:] if x.strip() not in ('','$')]
        return int(cells[col].replace(',','').replace('(','-').replace(')',''))

    flows=[]
    balances=[]
    # Balance sheet has a January middle column; cash flow does not.
    for year,i,b in [(2023,1,2),(2024,0,0)]:
        revenue=value(11,4+i)
        income=value(106,i)
        if income!=value(24,4+i):
            raise ValueError('Nine-month earnings mismatch')
        cfo=value(118,i)
        capex=-value(121,i)
        flows.append(dict(inventory_effect=value(114,i),payables_effect=value(115,i),end_year=year,cfo=cfo,capex=capex,fcf=cfo-capex,
                          net_income=income,cfo_to_income=round(cfo/income,3),
                          capex_pct_revenue=round(100*capex/revenue,3),
                          trade_wc_cash_effect=sum(value(n,i) for n in (113,114,115))))
        assets,liabilities=value(54,b),value(73,b)
        debt=sum(value(n,b) for n in (65,70,75))
        balances.append(dict(year=year,cash=value(50,b),inventory=value(52,b),
                             debt_ex_leases=debt,net_debt_ex_leases=debt-value(50,b),
                             due_within_year_ex_leases=value(65,b)+value(70,b),
                             working_capital=assets-liabilities,current_ratio=round(assets/liabilities,3),
                             trade_wc=value(51,b)+value(52,b)-value(66,b)))
    growth={k:round(100*(flows[1][k]/flows[0][k]-1),2) for k in ('cfo','capex','fcf','net_income')}
    return dict(source=evidence['source'],nine_months=flows,october=balances,
                growth_pct=growth,status='WITHHELD')


if __name__=='__main__':
    print(json.dumps(cash(),indent=2))
