import unittest
from gap_macro453 import macro
class Macro(unittest.TestCase):
    def test_periods(self):
        x=macro()
        self.assertEqual(x['sep_real_mom_pct'],[0.1,0.4,0.7])
        self.assertEqual(x['oct_cpi_yoy_pct'],2.6)
        self.assertIsNone(x['trade_down'])
    def test_boundary(self):
        self.assertNotIn('oct_cpi_yoy_pct',macro('2024-11-13T13:30:00Z'))
        self.assertNotIn('sep_real_mom_pct',macro('2024-10-01T00:00:00Z'))
