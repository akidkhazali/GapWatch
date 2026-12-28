import unittest
from gap_cash44 import cash

class Cash(unittest.TestCase):
    def test_cash(self):
        result=cash()
        self.assertEqual([p['fcf'] for p in result['nine_months']], [4340,6222])
        self.assertEqual(result['october'][1]['working_capital'],86938-102558)
        self.assertEqual(result['october'][0]['inventory'],63951)
    def test_cutoff(self):
        with self.assertRaises(ValueError): cash('2024-11-18T16:00:00-05:00')
