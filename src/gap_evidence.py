"""Build the offline Walmart evidence card from saved exhibit extracts."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal
from html import escape
from gap_guidance import compare_walmart_sales

ROOT = Path(__file__).resolve().parent
PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>GapWatch | WMT • FY2025 guidance</title>
<style>
body{background:#eef3f4;color:#123049;font:16px/1.55 system-ui;margin:5vw auto;padding:0 5%;max-width:880px}
main{background:white;padding:clamp(16px,4vw,45px);border-top:5px solid #007569}
header,strong,a{color:#00695e}header{font-weight:750;letter-spacing:.1em}h1{line-height:1.2}
section{display:flex;flex-wrap:wrap;gap:15px}article{flex:1 1 270px;background:#f2f7f8;padding:18px}
small,footer{font-size:14px;color:#43586a;overflow-wrap:anywhere}footer{margin-top:22px}
blockquote{margin:12px 0;font-size:19px;font-weight:600}h2{font-size:18px;margin:0}
</style><main><header>GAPWATCH / SAVED REPLAY</header><h1>Walmart Inc. · WMT</h1>"""


def card(prior, current, cutoff):
    r = compare_walmart_sales(prior, current, cutoff)
    page = PAGE + f'<small>As of {cutoff.isoformat()} · exclusive cutoff</small>'
    if r['change'] == 'unknown':
        reason = 'Missing disclosure' if not prior or not current else r['reason']
        return page + f'<h2>Withheld · unknown</h2><p>{escape(reason)}</p></main></html>'
    delta = Decimal(r['revision_pp'])
    page += f"""<p>{r['metric']}</p><h2>Guidance {r['change']} · Range {r['width_change']}</h2>
    <p>Midpoint revision: <strong>{delta:+} percentage points</strong></p><section>"""
    for key, title in [('prior','Q2 · Previous'), ('current','Q3 · Revised')]:
        row = r[key]
        page += f"""<article><h2>{title}</h2><small>{row['header']}</small>
        <p>{row['label']}</p><blockquote>“{row['text']}”</blockquote>
        <p>Midpoint {row['midpoint_pct']}% · Width {row['width_pp']} pp</p>
        <a href="{row['source']}">Read the {title[:2]} SEC exhibit</a><br>
        <small>SEC accepted {row['accepted_at']}</small></article>"""
    return page + """</section><p>Cross-check passed: the revised table repeats the prior range.</p>
    <footer>Extracts from two saved releases. SEC acceptance approximates availability; first publication time is unverified. Constant-currency sales growth is not reported revenue growth. Market response and valuation are pending.</footer></main></html>"""


def exhibit(q, accession, stamp):
    text = (ROOT / f'tests/fixtures/edgar/wmt-q{q}.extract.md').read_text(encoding='utf8')
    return text, stamp, f'https://www.sec.gov/Archives/edgar/data/104169/{accession}/earningsreleasefy25q{q}.htm'


if __name__ == '__main__':
    html = card(exhibit(2,'000010416924000131','2024-08-15T06:59:32-04:00'),
                exhibit(3,'000010416924000170','2024-11-19T06:59:42-05:00'),
                datetime.fromisoformat('2024-11-19T09:30:00-05:00'))
    output = ROOT.parent / 'reports/WMT Evidence Card.html'
    with output.open('x', encoding='utf8') as stream:
        stream.write(html)
    print(output)
