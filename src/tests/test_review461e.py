import unittest
from gap_review461e import snapshot, review

class Review(unittest.TestCase):
    def test_tamper(self):
        with self.assertRaises(ValueError):
            snapshot(b'{}')

    def test_no_invented_results(self):
        from gap_review461e import validate
        note=dict(quote='facts',event_counter='Stores showed no gains',loyalty_counter='Members showed no gains',comparison='Test groups',limitation='Selection')
        self.assertTrue(validate('falsification',note,'facts'))

    def test_reject(self):
        for change in [dict(quote='wrong'),dict(events='DIRECT'),dict(loyalty=' '),dict(verdict='buy')]:
            def fake(role,*args):
                return dict(quote='facts',events='INSUFFICIENT',loyalty='INSUFFICIENT',event_gap='attendance',loyalty_gap='usage') | change
            result=review({'quote':'facts'},fake)
            self.assertIn('evidence',result['errors'])
            self.assertEqual(result['gate'],'blocked')
            self.assertEqual(len(result['responses']),2)
