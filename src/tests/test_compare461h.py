import unittest
from gap_compare461h import score, KEY

class Compare(unittest.TestCase):
    def test_extremes(self):
        self.assertEqual(score(['withdraw_low']*len(KEY))['unnecessary'],sum(KEY))
        self.assertEqual(score(['keep_high']*len(KEY))['unsupported'],KEY.count(False))
    def test_invalid(self):
        for row in [[],['keep']*len(KEY),['withdraw_low']*(len(KEY)+1)]:
            with self.assertRaises(ValueError): score(row)
