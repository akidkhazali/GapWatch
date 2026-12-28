import unittest
from gap_industry452 import compare

class Industry(unittest.TestCase):
    def test_context(self):
        x=compare()
        self.assertEqual(x['growth_pct'],[5,2,2.2,2.6])
        self.assertIsNone(x['share_change'])
        self.assertFalse(x['committee_eligible'])
    def test_cutoff(self):
        with self.assertRaises(ValueError): compare('2024-11-18T16:00:00-05:00')
    def test_revision(self):
        with self.assertRaises(ValueError): compare(text='changed')
