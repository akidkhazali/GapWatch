import unittest

from gap_baseline import measure


class GapBaselineTest(unittest.TestCase):
    def test_split_and_market_return(self):
        row = measure(200, 2, 105, 108, 500, 505)
        self.assertAlmostEqual(row['gap'], 0.05)
        self.assertAlmostEqual(row['relative_return'], 108/105 - 505/500)
        self.assertGreater(row['continuation'], 0)
        self.assertLess(row['fade'], 0)

    def test_missing_outcome_keeps_gap(self):
        row = measure(100, 1, 105, None, 500, 505)
        self.assertAlmostEqual(row['gap'], 0.05)
        self.assertIsNone(row['relative_return'])
        self.assertIsNone(row['continuation'])
