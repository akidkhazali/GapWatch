"""Point-in-time SEC filing metadata baseline; no market data required."""
import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.parse import quote, urljoin
from urllib.request import Request, urlopen

SUBMISSIONS = 'https://data.sec.gov/submissions/'
ARCHIVE = 'https://www.sec.gov/Archives/edgar/data/'
LABELS = {'2.02': 'results_of_operations', '1.01': 'material_agreement',
          '5.02': 'leadership_or_compensation', '2.05': 'exit_or_disposal_costs',
          '4.02': 'financial_statement_nonreliance'}


def morning(cik, start, cutoff, get_json):
    if start.utcoffset() is None or cutoff.utcoffset() is None or start >= cutoff:
        raise ValueError('Provide increasing timezone-aware timestamps')
    if not re.fullmatch(r'[0-9]{1,10}', cik) or not int(cik):
        raise ValueError('Invalid CIK')
    filings = get_json(f'{SUBMISSIONS}CIK{int(cik):010d}.json')['filings']
    pages = [filings['recent']]
    # Filing dates can differ from timestamps; scan all history metadata.
    for page in filings['files']:
        pages.append(get_json(SUBMISSIONS + quote(page['name'], safe='')))
    events = {}
    for page in pages:
        for form, accession, timestamp, items, document in zip(
            *(page[key] for key in ('form', 'accessionNumber', 'acceptanceDateTime', 'items', 'primaryDocument')), strict=True
        ):
            if form not in ('8-K', '8-K/A'):
                continue
            accepted = datetime.fromisoformat(timestamp)
            if accepted.utcoffset() is None:
                raise ValueError(f'Missing timestamp timezone: {accession}')
            if not start <= accepted < cutoff or accession in events:
                continue
            codes = sorted(set(re.findall(r'\b\d\.\d{2}\b', items or '')))
            base = f'{ARCHIVE}{int(cik)}/{accession.replace("-", "")}/'
            events[accession] = dict(accession=accession, form=form, items=codes,
                accepted_at=accepted.astimezone(timezone.utc).isoformat(),
                label=next((LABELS[c] for c in codes if c in LABELS), 'other_or_unknown'),
                surprise='unknown', document_url=base+quote(document, safe=''),
                index_url=base+accession+'-index.htm')
    ordered = sorted(events.values(), key=lambda e: (e['accepted_at'], e['accession']))
    return dict(cik=str(int(cik)), start=start.isoformat(), cutoff=cutoff.isoformat(),
        filing_count=len(ordered), items=sorted({c for e in ordered for c in e['items']}),
        minutes_since_latest=(cutoff-datetime.fromisoformat(ordered[-1]['accepted_at'])).total_seconds()/60 if ordered else None,
        events=ordered)


class _Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.cells = []
        self.parts = []
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':
            self.cells, self.href = [], None
        elif tag == 'td':
            self.parts = []
        elif tag == 'a' and self.href is None:
            self.href = dict(attrs).get('href')

    def handle_data(self, data):
        self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'td':
            self.cells.append(''.join(self.parts).strip())
        elif tag == 'tr' and self.href and len(self.cells) >= 4:
            self.rows.append((self.cells[3], self.href))


def exhibits(html, base):
    parser = _Rows()
    parser.feed(html)
    return sorted({url for kind, href in parser.rows if re.fullmatch(r'EX-99(?:\.\d+)?', kind.upper())
                   and (url := urljoin(base, href)).startswith(base)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cik', nargs='+', required=True)
    parser.add_argument('--start', required=True, type=datetime.fromisoformat)
    parser.add_argument('--cutoff', required=True, type=datetime.fromisoformat)
    parser.add_argument('--user-agent', required=True, help='Your application name and contact email for SEC fair access')
    parser.add_argument('--raw-dir', type=Path, help='Also download filing HTML and EX-99 exhibits here')
    args = parser.parse_args()

    def fetch(url):
        time.sleep(0.25)
        with urlopen(Request(url, headers={'User-Agent': args.user_agent}), timeout=25) as response:
            return response.read()

    result = []
    for cik in args.cik:
        row = morning(cik, args.start, args.cutoff, lambda url: json.loads(fetch(url)))
        if args.raw_dir:
            for event in row['events']:
                directory = args.raw_dir / row['cik'] / event['accession']
                directory.mkdir(parents=True, exist_ok=True)
                index = fetch(event['index_url'])
                (directory / 'index.htm').write_bytes(index)
                base = event['index_url'].rsplit('/', 1)[0] + '/'
                event['exhibit_urls'] = exhibits(index.decode('utf-8', errors='replace'), base)
                for number, url in enumerate([event['document_url'], *event['exhibit_urls']]):
                    (directory / f'document-{number:02d}.raw').write_bytes(fetch(url))
                (directory / 'sources.json').write_text(json.dumps(event, indent=2), encoding='utf-8')
        result.append(row)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
