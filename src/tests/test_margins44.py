import unittest
from gap_margins import margins

class Margins(unittest.TestCase):
    def test_reconcile(self):
        m=margins()
        self.assertEqual(m['bridge_usd_m'],[2407,220,-2121,506])
        self.assertEqual(m['operating_margin_pct'],[3.86,3.96])
    def test_early(self):
        with self.assertRaises(ValueError): margins('2024-11-18T16:00:00-05:00')
