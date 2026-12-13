import unittest
from gapwatch_web import PILOT, PILOT_DATES, price_results


class PriceDisplayTest(unittest.TestCase):
    def test_distinguishes_missing_benchmark_from_missing_stock(self):
        rows = {s: [{'09:00': {'close': 100}, '10:00': {'close': 101}} for _ in PILOT_DATES] for s in PILOT}
        rows['XLK'][0]['09:00'] = None
        rows['AAPL'][1]['09:00'] = None
        html = price_results({'symbols': rows, 'complete_pairs': 10, 'expected_pairs': 12})
        for text in ('10 / 12', '5 / 9', 'XLK price missing', 'Stock price missing', 'Benchmark', 'Jan 29, 2025', '$101.00'):
            self.assertIn(text, html)
