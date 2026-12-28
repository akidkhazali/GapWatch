import unittest
from gap_confidence461f import snapshot, ceiling, assess

class Confidence(unittest.TestCase):
    def test_tamper(self):
        with self.assertRaises(ValueError):
            snapshot(b'{}')

    def test_support(self):
        self.assertEqual(ceiling([],False,'untested'),'low')
        self.assertEqual(ceiling(['a','a'],False,'supports'),'medium')
        self.assertEqual(ceiling(['a','b'],False,'supports'),'high')
        self.assertEqual(ceiling(['a','b'],True,'supports'),'medium')
        self.assertEqual(ceiling(['a','b'],False,'weakens'),'low')

    def test_limits(self):
        note=dict(quote='facts',observation='high',events='medium',loyalty='high',
                  event_reason='missing exposure',loyalty_reason='no member split',upgrade='matched transaction growth cohorts')
        result=assess({'quote':'facts'},lambda *args:note)
        self.assertEqual(result['effective'],dict(observation='high',events='low',loyalty='low'))
        self.assertEqual(result['response'],note)
        for change in [dict(quote='other'),dict(events='certain'),dict(upgrade=' '),dict(upgrade='Compare revenue growth')]:
            self.assertEqual(assess({'quote':'facts'},lambda *args:note|change)['gate'],'blocked')
