import unittest
from datetime import datetime

import gap_edgar


class EdgarTest(unittest.TestCase):
    def test_morning_deduplicates_and_excludes_cutoff(self):
        root = 'https://data.sec.gov/submissions/'
        columns = dict(form=['8-K', '8-K/A', '10-Q'],
                       accessionNumber=['0000320193-24-000001','0000320193-24-000002','0000320193-24-000003'],
                       acceptanceDateTime=['2024-07-31T13:00:00Z','2024-07-31T13:30:00Z','2024-07-31T13:10:00Z'],
                       items=['2.02,9.01','',''], primaryDocument=['a.htm','b.htm','c.htm'])
        payloads = {root+'CIK0000320193.json': {'filings': {'recent': columns, 'files': [{'name':'older.json','filingFrom':'2024-07-30','filingTo':'2024-07-31'}]}}, root+'older.json': columns}
        row = gap_edgar.morning('320193', datetime.fromisoformat('2024-07-30T16:00-04:00'), datetime.fromisoformat('2024-07-31T09:30-04:00'), payloads.__getitem__)
        self.assertEqual(row['filing_count'], 1)
        self.assertEqual(row['minutes_since_latest'], 30)
        self.assertEqual(row['items'], ['2.02', '9.01'])
        self.assertEqual(row['events'][0]['label'], 'results_of_operations')
        self.assertTrue(row['events'][0]['document_url'].endswith('/320193/000032019324000001/a.htm'))
        self.assertEqual(row['events'][0]['surprise'], 'unknown')

    def test_archive_discovery_selects_earnings_release(self):
        html = '<table><tr><td>1</td><td>Main</td><td><a href="x.htm">x.htm</a></td><td>8-K</td></tr><tr><td>2</td><td>Release</td><td><a href="ex99.htm">ex99.htm</a></td><td>EX-99.1</td></tr></table>'
        base = 'https://www.sec.gov/Archives/edgar/data/1/123/'
        self.assertEqual(gap_edgar.exhibits(html, base), [base+'ex99.htm'])
