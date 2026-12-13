import unittest
from gapwatch import relative_return

class PriceTest(unittest.TestCase):
    def test_relative_return_requires_both_complete_pairs(self):
        def pair(a, b):
            return {'09:00': {'close': a}, '10:00': {'close': b}}
        self.assertAlmostEqual(relative_return(pair(100, 102), pair(200, 202)), 0.01)
        self.assertIsNone(relative_return(pair(100, 102), {'09:00': None, '10:00': None}))
