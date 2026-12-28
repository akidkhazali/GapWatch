"""WMT retrospective preview adapter. No inference of annual consensus."""
import re,html,hashlib,urllib.request as http
from datetime import datetime
from decimal import Decimal
URL='https://www.benzinga.com/24/11/42047989/walmart-q3-earnings-preview-will-eps-beat-streak-continue-analysts-says-retailer-should-remain-a-core-holding'
QUOTE="Earnings Estimates: Analysts expect Walmart to report third-quarter revenue of $167.72 billion, up from $160.8 billion in last year's third quarter, according to data from Benzinga Pro."
STAMP='November 18, 2024, 3:49 PM ET'
AT='2024-11-18T15:49:00-05:00'
CUTOFF='2024-11-18T16:00:00-05:00'

def preview():
    return dict(issuer='WMT',period='FY25Q3',metric='reported revenue USD bn',kind='analyst preview',at=AT,url=URL,text=QUOTE)

def assess(row):
    if row.get('at')!=AT or datetime.fromisoformat(row['at'])>datetime.fromisoformat(CUTOFF) or row!=preview():
        raise ValueError('Unapproved preview or cutoff')
    expected=Decimal(re.findall(r'\$(\d+\.\d+) billion',row['text'])[0])*1000
    actual=169588 # Q3 SEC exhibit, consolidated total revenues, USD m
    return dict(expected_m=int(expected),actual_m=actual,difference_m=int(actual-expected),annual_consensus=None,scope='Quarterly preview only; no verified archive vintage')

def research():
    row=preview();mode='reviewed excerpt'
    try:
        with http.urlopen(URL,timeout=10) as response:
            raw=response.read(4000000).decode('utf8')
        text=' '.join(html.unescape(re.sub('<[^>]*>',' ',raw)).split())
        if STAMP in text and QUOTE in text: mode='live match'
        else: mode+='; page mismatch, review required'
    except (OSError,UnicodeError) as exc:
        mode+='; refresh failed '+str(getattr(exc,'code',type(exc).__name__))
    return dict(row,**assess(row),retrieval=mode,sha256=hashlib.sha256(QUOTE.encode()).hexdigest())
