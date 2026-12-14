import unittest

from gap_costs import net_return


class CostTest(unittest.TestCase):
    def test_four_fills(self):
        quotes = [{'bid': 99, 'ask': 101}] * 4
        self.assertAlmostEqual(net_return(.05, 1, quotes, 2), .0092)
        self.assertAlmostEqual(net_return(-.05, -1, quotes, 2), -.0908)

    def test_missing_spread_is_not_free(self):
        self.assertIsNone(net_return(.05, 1, [{}] * 4, 2))
        self.assertEqual(net_return(0, 0, [{}] * 4, 2), 0)
