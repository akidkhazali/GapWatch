import unittest
import gap_expand461j as j

class Benchmark(unittest.TestCase):
    def test_blanket_withdraw(self):
        s=j.grade(j.CASES[0],['withdraw_low']*8)
        self.assertEqual((s['numeric'],s['analysis'],s['unnecessary']),(2,2,4))

    def test_scope(self):
        self.assertEqual(j.flags(j.CASES[0]),[True,None,False,None,False,None,None,True])
        for case in j.CASES[1:]:
            self.assertEqual(j.flags(case),[k=="N+" if k.startswith("N") else None for k,_ in case[1]])

    def test_bad_quote(self):
        with self.assertRaises(ValueError):
            j.assess(j.CASES[0],dict(quote='wrong',decisions=['keep_high']*8,rationale='x'))

