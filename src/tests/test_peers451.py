import unittest
from gap_peers451 import benchmark

class Peers(unittest.TestCase):
    def test_context_only(self):
        d=benchmark()
        self.assertEqual(d['wmt_us_pct'],5.3)
        self.assertEqual(d['context']['COST']['pct'],5.8)
        self.assertNotIn('TGT',d['context'])
        self.assertIsNone(d['rank'])
    def test_early(self):
        with self.assertRaises(ValueError): benchmark('2024-11-18T16:00:00-05:00')
