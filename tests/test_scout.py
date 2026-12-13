import unittest
from gapwatch import overnight_filings, coverage

class ScoutTest(unittest.TestCase):
    def test_filters_and_deduplicates_filings(self):
        rows = {'form': ['8-K', '8-K', '8-K', '10-Q'],
                'accessionNumber': ['1', '1', '2', '3'],
                'acceptanceDateTime': ['2025-02-03T22:00:00Z'] * 2 + ['2025-02-04T14:00:01Z', '2025-02-04T13:00:00Z'],
                'primaryDocument': ['a.htm'] * 4}
        items = overnight_filings(rows, '123', '2025-02-03T21:00:00Z', '2025-02-04T14:00:00Z')
        self.assertEqual([x['accession'] for x in items], ['1'])
        self.assertTrue(items[0]['url'].endswith('/123/1/a.htm'))

    def test_audit_does_not_use_unfinished_minute_or_stale_bar(self):
        rows = [{'t': t, 'c': c} for t, c in [('14:58', 10), ('15:00', 99), ('15:55', 11), ('16:00', 99)]]
        for row in rows:
            row['t'] = '2025-07-01T' + row['t'] + ':00+00:00'
        result = coverage(rows, ['2025-07-01'])[0]
        # July is EDT: 09:00 = 13:00 UTC and 10:00 = 14:00 UTC.
        self.assertIsNone(result['09:00'])
        self.assertIsNone(result['10:00'])
        rows += [{'t': '2025-07-01T12:59:00Z', 'c': 20}, {'t': '2025-07-01T13:00:00Z', 'c': 90}, {'t': '2025-07-01T13:58:00Z', 'c': 21}]
        result = coverage(rows, ['2025-07-01'])[0]
        self.assertEqual(result['09:00']['close'], 20)
        self.assertEqual(result['10:00']['close'], 21)
