import unittest
from gap_expand461j import CASES
import gap_verify461n as v

class Verify(unittest.TestCase):
    def test_spread(self):
        q=CASES[1][0]
        self.assertTrue(v.check(q,'Revenue growth led operating income growth by 15 percentage points.'))
        self.assertFalse(v.check(q,'Operating income growth led revenue growth by 15 percentage points.'))
        self.assertIsNone(v.check(q,'Hiring caused the decline.'))
    def test_levels(self):
        q=CASES[2][0]
        self.assertIs(v.check(q,'Free cash flow grew 100%.'),False)
        self.assertIs(v.check(q,'Free cash flow increased by $5 million.'),True)
        self.assertTrue(v.check(q.replace('0 to 5.', '2 to 5.'),'Free cash flow grew 150%.'))

    def test_tie(self):
        self.assertIs(v.check(CASES[1][0],'Revenue outgrew paying accounts.'),False)

    def test_pack(self):
        from gap_pack461l import core,TIME
        result=core(TIME)['verification']
        self.assertEqual(result['fcf_change_usd_m'],1882)
        self.assertEqual(result['inventory_cash_delta_usd_m'],-1879)
        self.assertIsNone(result['consensus'])
        self.assertEqual(result['guidance_kind'],'outlook, not actuals')

    def test_benchmark_path(self):
        from gap_expand461j import flags
        for case in CASES:
            self.assertEqual(flags(case),[k=='N+' if k.startswith('N') else None for k,_ in case[1]])



