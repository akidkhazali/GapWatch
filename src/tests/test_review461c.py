import unittest
from gap_specialists461b import review, FINANCE

class Review(unittest.TestCase):
    def test_unsupported(self):
        def fake(role,*args):
            return dict(quote='transactions',price_review='prices caused growth',seasonal_review='holidays caused growth',test='compare peers')
        report=review(dict(Growth='transactions'),fake,jobs=FINANCE)
        self.assertEqual(set(report['errors']),{'comparability','causality'})
        self.assertEqual(report['gate'],'blocked')
