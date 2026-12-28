"""Post-release WMT committee: derived evidence, not verbatim filings."""
from gap_statements import retrieve
from gap_growth import growth
from gap_margins import margins
from gap_cash44 import cash

TASKS={
    'fundamental':'Cite Growth. Distinguish transactions from ticket and avoid predicting persistence.',
    'expectations':'Cite Limits. Why do guidance increases not establish a beat? State consensus and surprise are unknown.',
    'accounting':'Cite Cash. Contrast nine-month FCF with conversion. Do not infer quarterly cash.',
    'bull':'Cite Margins. Make a conditional case and acknowledge expense pressure.',
    'bear':'Cite Balance. Weigh liquidity risk against lower debt; do not infer distress.',
    'auditor':'Challenge one prior inference. Cite relevant evidence and end with one specific question ending in ?'
}


def metrics(asof, actual):
    statement: dict=retrieve(asof)
    g,m=growth(asof),margins(asof)
    c: dict=cash(asof)
    revenue=statement['usd_m']['Q3']['Total revenues']
    if actual['text']!=f'Q3 FY25 reported total revenues: USD {revenue} million.' or any(
            x['source']!=actual['url'] for x in (statement,g,m,c)):
        raise ValueError('Conflicting event evidence')
    a,b=c['nine_months']
    x,y=c['october']
    texts={
        'Growth':f"Q3 FY25 revenue grew {g['reported_pct']}% rounded ({m['revenue_growth_pct']}%). US ex-fuel 13-week comps rose {g['us_comp_pct']}%, transactions {g['us_transactions_pct']}%, ticket {g['us_ticket_pct']}%.",
        'Margins':f"Q3 reported operating income grew {m['profit_growth_pct']}%. Operating margin rose {m['operating_margin_bps']} bps but expenses/revenue rose {m['expense_ratio_bps']} bps.",
        'Cash':f"Nine months to October 2023 vs 2024: FCF (CFO less capex) USD {a['fcf']}m to {b['fcf']}m; CFO/net income {a['cfo_to_income']}x to {b['cfo_to_income']}x.",
        'Balance':f"October 2023 vs 2024: net debt excluding leases USD {x['net_debt_ex_leases']}m to {y['net_debt_ex_leases']}m; current ratio {x['current_ratio']} to {y['current_ratio']}."
    }
    return {key:dict(text=text,kind='derived',url=actual['url'],at=statement['accepted']) for key,text in texts.items()}
