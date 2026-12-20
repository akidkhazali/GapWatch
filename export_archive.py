"""Local historical archive; each completed session is cached independently."""
import csv, json, os, time as clock, argparse
from bisect import bisect_right
from datetime import datetime, time, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.error import URLError
import exchange_calendars as xc
import xlsxwriter
from openpyxl import load_workbook
from gapwatch import alpaca_keys, fetch, timestamp
from coverage_pilot import ET

ROOT = Path(os.environ['LOCALAPPDATA']) / 'GapWatch'
CACHE = ROOT / 'archive-sip-bars-v1'
START, END = '2024-12-12', '2026-12-12'
# Oct 6 includes the PSKY -> SKYD symbol change, separate from WBD's removal.
CHANGES = [('2026-09-21','BE ILMN P','TAP TTD BLDR'),('2026-10-01','VYLR',''),('2026-10-06','TWLO SKYD','CTVA WBD PSKY'),('2026-11-04','OKTA','KVUE'),('2026-12-02','SN','AES')]

def membership():
    with (ROOT/'membership.csv').open() as f:
        book = {r['date']: set(r['tickers'].replace('-', '.').split(',')) for r in csv.DictReader(f)}
    assert max(book) == '2026-08-18'
    for day, adds, drops in CHANGES:
        book[day] = (book[max(book)] - set(drops.split())) | set(adds.split())
    return book

def request(endpoint, params):
    headers = {k.replace('_','-'):v for k,v in alpaca_keys().items()}
    assert all(headers.values()), 'Alpaca credentials missing'
    while True:
        for attempt in range(5):
            try:
                data = fetch('https://data.alpaca.markets/v2/stocks/'+endpoint+'?'+urlencode(params), headers)
                break
            except (URLError, TimeoutError) as exc:
                if attempt == 4 or getattr(exc,'code',500) in (400,401,403):
                    raise
                clock.sleep(2**(attempt+1))
        yield data
        if not data.get('next_page_token'):
            return
        params['page_token'] = data['next_page_token']


def session(day, members):
    path = CACHE / (day+'.json')
    if path.exists():
        return
    symbols = sorted(members | {'XLK','SPY'})
    result = {}
    for hour, minute in ((9,0),(9,30),(10,0)):
        end = datetime.combine(datetime.fromisoformat(day).date(),time(hour,minute),ET)
        chosen = {}
        for page in request('bars',dict(symbols=','.join(symbols),feed='sip',timeframe='1Min',adjustment='raw',limit=10000,asof='-',start=(end-timedelta(minutes=3)).isoformat(),end=(end-timedelta(minutes=1)).isoformat())):
            for symbol, bars in (page.get('bars') or {}).items():
                for bar in bars:
                    if end-timedelta(minutes=2) <= timestamp(bar['t'])+timedelta(minutes=1) <= end:
                        chosen[symbol] = [bar['c'],bar['t']]
        result[f'{hour:02}:{minute:02}'] = chosen
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(result),encoding='utf8')
    temporary.replace(path)


def export(items, filename):
    staging = filename.with_suffix('.tmp.xlsx')
    count = 0
    with xlsxwriter.Workbook(staging,{'constant_memory':True,'tmpdir':str(ROOT),'strings_to_formulas':False,'strings_to_urls':False}) as book:
        head = book.add_format({'bold':True,'bg_color':'#123650','font_color':'white'})
        pct = book.add_format({'num_format':'0.000%'})
        intro = book.add_worksheet('Readme')
        intro.set_column(0,0,115)
        for i,line in enumerate(['GapWatch | S&P 500 historical archive',f'Requested range: {START} to {END}; trading sessions only.',
            'Membership: community historical snapshots (fja05680/sp500) plus provisional late-2026 changes.',
            'Late-2026 changes: https://financhle.com/sp500-additions-and-removals; verify before research use.',
            'Source: Alpaca SIP. Prices here are raw minute-bar closes, not quote midpoints or auction prices.',
            'Latest completed bar ending within two minutes of each cutoff; times are New York time.',
            'XLK is shown as a comparison only; it is not the sector benchmark for every stock. SPY is market-wide.',
            'Blank price or return means unavailable. No imputation. These are not executable prices.',
            'Not included in this export: full-universe quote midpoints, filings, previous closes, pre-open volume, split adjustments.']):
            intro.write(i,0,line,head if not i else None)
        for name, columns in [('Inputs',['Session ET','Ticker','9:00 close','Pre-9:30 close','XLK pre-9:30','SPY pre-9:30']),('Outcomes',['Session ET','Ticker','10:00 close','XLK 10:00','SPY 10:00','Return vs XLK','Return vs SPY'])]:
            ws=book.add_worksheet(name); ws.freeze_panes(1,2); ws.set_column(0,len(columns)-1,19)
            if name=='Outcomes': ws.set_column(5,6,19,pct)
            ws.write_row(0,0,columns,head); n=0
            for day,members in items:
                a=json.loads((CACHE/(day+'.json')).read_text())
                def val(t,s): return a[t].get(s,[None])[0]
                def ret(s,b):
                    x,y,z,w=(val('09:30',s),val('10:00',s),val('09:30',b),val('10:00',b))
                    return y/x-w/z if all((x,y,z,w)) else None
                for s in sorted(members):
                    n+=1
                    row=[day,s]+([val('09:00',s),val('09:30',s),val('09:30','XLK'),val('09:30','SPY')] if name=='Inputs' else [val('10:00',s),val('10:00','XLK'),val('10:00','SPY'),ret(s,'XLK'),ret(s,'SPY')]); ws.write_row(n,0,row)
            ws.autofilter(0,0,n,len(columns)-1); count=n
        intro.write(10,0,f'Included: {len(items)} sessions; {count:,} stock-days; {items[0][0]} through {items[-1][0]}.')
    with_workbook=load_workbook(staging,read_only=True)
    assert all(with_workbook[s].max_row==count+1 for s in ('Inputs','Outcomes'))
    with_workbook.close(); staging.replace(filename)
    print(filename,count,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--sample',action='store_true'); args=parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    book=membership(); dates=sorted(book)
    sessions=[d.date().isoformat() for d in xc.get_calendar('XNYS',start=START,end=END).sessions_in_range(START,'2026-12-11')]
    items=[(d,book[dates[bisect_right(dates,d)-1]]) for d in sessions]
    if args.sample: items=items[-3:]
    with ThreadPoolExecutor(4) as pool:
        for i,_ in enumerate(pool.map(lambda x:session(*x),items),1):
            if i%10==0: print(f'{i}/{len(items)} sessions',flush=True)
    export(items,ROOT/('GapWatch SP500 Preview.xlsx' if args.sample else 'GapWatch SP500 Archive.xlsx'))
