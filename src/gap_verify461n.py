"""Bounded evidence grammars. None means not checked, never approved."""
import re
from decimal import Decimal
from gap_numeric461i import NUMBER, PACKET, evaluate, growth

METRIC = '(revenue|paying accounts|operating income|sales|operating profit|free cash flow)'


def verification(at):
    from gap_cash44 import cash
    data: dict=cash(at)
    a,b=data['nine_months']
    def delta(key):
        return b[key]-a[key]
    for row in (a,b):
        if row['cfo']-row['capex']!=row['fcf'] or row['net_income']<=0:
            raise ValueError('Invalid FCF or conversion base')
    return dict(period='Nine months to October 2024 vs 2023',source=data['source'],
                growth_pct=data['growth_pct'],fcf_change_usd_m=delta('fcf'),
                inventory_cash_delta_usd_m=delta('inventory_effect'),
                payables_cash_delta_usd_m=delta('payables_effect'),
                guidance_kind='outlook, not actuals',consensus=None,surprise=None,
                restriction='No expectations comparison. Reported profit growth is not adjusted growth.')


def check(quote, claim):
    if PACKET.fullmatch(quote):
        return evaluate(quote,[claim])['checks'][0]
    text=claim.lower().removesuffix('.')
    rates={}
    if ' | YoY: ' in quote:
        for item in quote.split(' | YoY: ',1)[1].split('. ',1)[0].rstrip('.').lower().split(', '):
            m=re.fullmatch(rf'{METRIC} (\+?{NUMBER})%',item)
            if not m or m[1] in rates or m[2].startswith('+-'):
                return None
            rates[m[1]]=Decimal(m[2])
    m=re.fullmatch(rf'{METRIC} growth led {METRIC} growth by ({NUMBER}) percentage points?',text)
    if m and m[1] in rates and m[2] in rates:
        return Decimal(m[3])>0 and rates[m[1]]-rates[m[2]]==Decimal(m[3])
    m=re.fullmatch(rf'{METRIC} outgrew {METRIC}',text)
    if m and m[1] in rates and m[2] in rates:
        return rates[m[1]]>rates[m[2]]
    m=re.fullmatch(rf'{METRIC} and {METRIC} growth were equal',text.replace('account growth','paying accounts growth'))
    if m and m[1] in rates and m[2] in rates:
        return rates[m[1]]==rates[m[2]]
    levels={}
    marker=' annual results (prior to current, USD millions): '
    if marker in quote:
        for item in quote.split(marker,1)[1].lower().removesuffix('.').split('; '):
            m=re.fullmatch(rf'{METRIC} ({NUMBER}) to ({NUMBER})',item)
            if not m or m[1] in levels:
                return None
            levels[m[1]]=Decimal(m[2]),Decimal(m[3])
    m=re.fullmatch(rf'{METRIC} increased by \$({NUMBER}) million',text)
    if m and m[1] in levels:
        before,after=levels[m[1]]
        return after-before==Decimal(m[2])>0
    m=re.fullmatch(rf'{METRIC} (grew|rose|declined) ({NUMBER})%',text)
    if m:
        if m[1] in levels:
            before,after=levels[m[1]]
            if before<=0:
                return False
            rates[m[1]]=growth(after,before)
        if m[1] in rates:
            return Decimal(m[3])>0 and rates[m[1]]==Decimal(m[3])*(-1 if m[2]=='declined' else 1)
    return None

