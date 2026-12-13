"""Local-only SEC filing search."""
from datetime import datetime
from functools import lru_cache
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from gapwatch import alpaca_keys, audit_prices, fetch, overnight_filings, relative_return, timestamp


PILOT = ('AAPL', 'MSFT', 'NVDA', 'XLK')
PILOT_DATES = ('2025-01-29', '2025-01-30', '2025-01-31')


def price_panel(requested):
    intro = ('<section id="price-check" class="price-check"><h2>Historical price coverage</h2>'
             '<p>AAPL, MSFT, NVDA and XLK · Jan 29–31, 2025 · New York time</p>'
             '<form action="/#price-check" method="get"><button name="prices" value="1">Run price check</button></form>')
    try:
        keys = alpaca_keys()
    except (OSError, UnicodeError):
        return intro + '<p role="alert">Could not read the local GapWatch .env file. Save it as UTF-8 and check file permissions.</p></section>'
    if not all(keys.values()):
        return intro + '<p>Alpaca is not configured. Set both API credentials locally and restart GapWatch.</p></section>'
    if not requested:
        return intro + '</section>'
    try:
        data = audit_prices(PILOT, PILOT_DATES, keys)
    except (URLError, TimeoutError, ValueError, KeyError, ZoneInfoNotFoundError) as exc:
        code = getattr(exc, 'code', None)
        detail = f' (HTTP {code})' if isinstance(code, int) else ''
        return intro + f'<p role="alert">Alpaca price check failed{detail}. Check credentials, SIP access, and connectivity.</p></section>'
    return intro + price_results(data) + '</section>'


def price_results(data):
    rows = data['symbols']
    scored = 0
    sessions = []
    for index, day in enumerate(PILOT_DATES):
        label = datetime.fromisoformat(day).strftime('%b %d, %Y')
        session = [f'<table><caption>{label}</caption><thead><tr><th scope="col">Ticker</th>'
                   '<th scope="col">9:00 AM</th><th scope="col">10:00 AM</th>'
                   '<th scope="col">vs. XLK</th></tr></thead><tbody>']
        for symbol in PILOT:
            row = rows[symbol][index]
            prices = [f'${row[t]["close"]:,.2f}' if row[t] else '<span class="missing">Missing</span>'
                      for t in ('09:00', '10:00')]
            delta = relative_return(row, rows['XLK'][index]) if symbol != 'XLK' else None
            if symbol == 'XLK':
                comparison = '<span>Benchmark</span>'
            elif delta is not None:
                scored += 1
                tone = 'up' if delta > 0 else 'down' if delta < 0 else ''
                comparison = f'<strong class="{tone}">{100 * delta:+.2f} pp</strong>'
            else:
                reason = 'Stock price missing' if not all(row[t] for t in ('09:00', '10:00')) else 'XLK price missing'
                comparison = f'<span class="missing">{reason}</span>'
            session.append(f'<tr><th scope="row">{symbol}</th><td>{prices[0]}</td>'
                           f'<td>{prices[1]}</td><td>{comparison}</td></tr>')
        sessions.append(''.join(session) + '</tbody></table>')
    return (f'<div class="price-summary"><div><strong>{data["complete_pairs"]} / {data["expected_pairs"]}</strong>'
            f'<span>Complete price pairs</span></div><div><strong>{scored} / {(len(PILOT) - 1) * len(PILOT_DATES)}</strong>'
            '<span>Stock-day comparisons vs. XLK</span></div></div>' + ''.join(sessions)
            + '<p class="price-note">vs. XLK is the stock’s 9–10 AM return minus XLK’s return, in percentage points (pp). '
            'Prices are historical minute-bar closes from Alpaca SIP, not executable quotes.</p>')


@lru_cache(maxsize=4)
def ticker_index(agent, loader):
    data = loader('https://www.sec.gov/files/company_tickers.json', {'User-Agent': agent})
    return {row['ticker'].upper().replace('.', '-'): row for row in data.values()}


def search(ticker, start, end, agent, loader=fetch):
    eastern = ZoneInfo('America/New_York')
    try:
        start, end = (datetime.strptime(value, '%Y-%m-%dT%H:%M').replace(tzinfo=eastern)
                      for value in (start, end))
    except ValueError:
        raise ValueError('Enter a valid start and end date and time.') from None
    if start >= end:
        raise ValueError('Start must be before end.')
    ticker = ticker.strip().upper().replace('.', '-')
    if not ticker:
        raise ValueError('Enter a ticker, such as AAPL.')
    try:
        company = ticker_index(agent, loader).get(ticker)
    except URLError:
        pilot = {'AAPL': (320193, 'Apple Inc.'), 'MSFT': (789019, 'Microsoft Corp.'),
                 'NVDA': (1045810, 'NVIDIA Corp.')}
        if ticker not in pilot:
            raise
        cik, title = pilot[ticker]
        company = {'cik_str': cik, 'title': title}
    if not company:
        raise ValueError(f'Ticker {ticker} was not found in the SEC directory.')
    cik = int(company['cik_str'])
    data = loader(f'https://data.sec.gov/submissions/CIK{cik:010}.json', {'User-Agent': agent})
    rows = overnight_filings(data['filings']['recent'], cik, start.isoformat(), end.isoformat())
    return company['title'], rows


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != '/':
            self.send_error(404)
            return
        query = parse_qs(url.query, keep_blank_values=True)
        ticker, start, end = (query.get(key, [default])[0] for key, default in (
            ('ticker', 'AAPL'), ('start', '2025-01-30T16:00'), ('end', '2025-01-31T09:00')))
        result = ''
        status = 200
        if any(key in query for key in ('ticker', 'start', 'end')):
            try:
                name, rows = search(ticker, start, end, os.environ['SEC_USER_AGENT'])
                result = f'<section><h2>{escape(name)} · {len(rows)} filings</h2>'
                eastern = ZoneInfo('America/New_York')
                for row in reversed(rows):
                    accepted = timestamp(row['accepted']).astimezone(eastern).strftime('%b %d, %Y · %I:%M %p %Z')
                    result += f'<article><a href="{escape(row["url"])}">Open SEC 8-K</a><span>{accepted}</span></article>'
                result += ('</section>' if rows else '<p>No matching 8-Ks in the SEC recent-filings index.</p></section>')
            except (URLError, TimeoutError, KeyError, ZoneInfoNotFoundError):
                status = 503
                result = '<p role="alert">Search unavailable. Check SEC access and time zone setup, then try again.</p>'
            except ValueError as exc:
                status = 400
                result = f'<p role="alert">{escape(str(exc))}</p>'
        prices = price_panel(query.get('prices') == ['1'])
        body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>GapWatch | Filing search</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1723;color:#eef4fa;font:16px system-ui}}
main{{width:min(100% - 2rem,46rem);margin:clamp(2rem,8vw,6rem) auto}}h1{{font-size:clamp(2.5rem,8vw,4rem);margin:.3rem 0}}
p,span{{color:#b8c7d9}}.brand,a{{color:#78e4c2}}form,section{{padding:1.3rem;background:#172638;border:1px solid #32485f;border-radius:1rem;margin:1.5rem 0}}
.fields{{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr))}}
label,input{{display:block}}input{{width:100%;margin:.4rem 0 0;background:#0d1723;color:#eef4fa;color-scheme:dark;border:1px solid #60778d;padding:.7rem;border-radius:.5rem;font:inherit}}
button{{margin-top:1rem;background:#78e4c2;color:#0d1723;border:0;border-radius:.5rem;padding:.75rem 1rem;font:700 1rem system-ui;cursor:pointer}}article{{display:flex;flex-wrap:wrap;gap:.4rem 1rem;justify-content:space-between;padding:.8rem 0;border-top:1px solid #32485f}}
.price-check form{{padding:0;border:0;margin:0 0 1rem}}.price-check button{{margin:0}}
.price-summary{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;margin:1rem 0}}
.price-summary div{{background:#0d1723;border:1px solid #32485f;border-radius:.6rem;padding:.7rem}}
.price-summary strong{{display:block;font-size:1.25rem}}.price-summary span,.price-note{{font-size:.87rem}}
.price-check table{{border-collapse:collapse;width:100%;margin:1rem 0;font-variant-numeric:tabular-nums;font-size:.9rem}}
.price-check caption{{text-align:left;font-weight:700;background:#22374c;padding:.55rem}}
.price-check th,.price-check td{{border-bottom:1px solid #32485f;text-align:right;padding:.5rem .3rem}}
.price-check th:first-child{{text-align:left}}.price-check thead{{color:#b8c7d9}}
.price-check .missing{{color:#ffd492}}.price-check .up{{color:#78e4c2}}.price-check .down{{color:#ffb3b6}}
@media(max-width:430px){{.price-check{{padding:.7rem}}.price-check table{{font-size:.78rem}}}}
</style><main><div class="brand">GAPWATCH / SEC EDGAR</div><h1>Filing search</h1>
<p>Find official company announcements by ticker. All times are New York time.</p>
<form method="get" action="/"><div class="fields">
<label>Stock ticker<input name="ticker" value="{escape(ticker)}" required maxlength="15"></label>
<label>From<input type="datetime-local" name="start" value="{escape(start)}" required></label>
<label>To<input type="datetime-local" name="end" value="{escape(end)}" required></label>
</div><button type="submit">Find filings</button></form>{result}
{prices}<footer><p>SEC recent filings and historical price research. No predictions.</p></footer></main></html>""".encode()
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    import argparse
    import webbrowser

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--open', action='store_true', help='Open the local page in your browser')
    args = parser.parse_args()
    if not os.getenv('SEC_USER_AGENT'):
        email = os.getenv('GAPWATCH_EMAIL', '').strip()
        if not email:
            raise SystemExit('Set SEC_USER_AGENT to GapWatch followed by your contact email.')
        os.environ['SEC_USER_AGENT'] = f'GapWatch {email}'
    with HTTPServer(('127.0.0.1', 8078), Page) as server:
        url = 'http://127.0.0.1:8078'
        print(f'GapWatch: {url} (Ctrl+C to stop)', flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
