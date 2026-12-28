import unittest
from gapwatch_web import search

class WebTest(unittest.TestCase):
    def test_ticker_resolves_and_returns_matching_filing(self):
        def fetch(url, headers):
            if url.endswith('company_tickers.json'):
                return {'0': {'ticker': 'AAPL', 'cik_str': 320193, 'title': 'Apple Inc.'}}
            self.assertTrue(url.endswith('CIK0000320193.json'))
            return {'filings': {'recent': {'form': ['8-K', '8-K'],
                'accessionNumber': ['1', '2'], 'acceptanceDateTime': ['2025-01-30T21:30:00Z', '2025-01-31T14:01:00Z'],
                'primaryDocument': ['apple.htm', 'late.htm']}}}
        name, rows = search('aapl', '2025-01-30T16:00', '2025-01-31T09:00', 'test', fetch)
        self.assertEqual(name, 'Apple Inc.')
        self.assertEqual([row['accession'] for row in rows], ['1'])

    def test_invalid_window_does_not_contact_sec(self):
        with self.assertRaisesRegex(ValueError, 'before'):
            search('AAPL', '2025-01-31T09:00', '2025-01-30T16:00', 'test', None)
