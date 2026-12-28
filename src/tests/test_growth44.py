import unittest
from gap_growth import growth

class Growth(unittest.TestCase):
    def test_scope(self):
        x=growth()
        self.assertEqual(x['us_comp_pct'],5.3)
        self.assertEqual(x['global_ecommerce_pct'],27)
        self.assertEqual(x['fx_pp'],-0.7)
        with self.assertRaises(ValueError): growth(drivers='modified')
        with self.assertRaises(ValueError): growth('2024-11-18T16:00:00-05:00')

    def test_bridge(self):
        x=growth()
        self.assertEqual(x['increase_usd_m'],[8564,220,8784])
        self.assertIsNone(x['organic_pct'])
