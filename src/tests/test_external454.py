import unittest
from gap_external454 import review
class External(unittest.TestCase):
    def test_context(self):
        d=review()
        self.assertEqual(d['online_grocery_pct'],37)
        self.assertIsNone(d['switching'])
        self.assertIsNone(d['affluent_share_gain'])
        self.assertFalse(d['committee_eligible'])
    def test_date(self):
        self.assertNotIn('online_grocery_pct',review('2024-08-06T18:00:00-04:00'))
