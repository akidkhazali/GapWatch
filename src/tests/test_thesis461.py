import unittest
from gap_thesis461 import check

Q = 'Transactions increased.'
NOTE = dict(quote=Q, thesis='Persistent growth', mechanism='Repeat visits', assumption='Retention', alternative='Temporary promotions', falsifier='Traffic reverses', confidence='low', rationale='Short history')

class Thesis(unittest.TestCase):
    def test_accept(self):
        self.assertEqual(check(NOTE,Q), NOTE)

    def test_reject(self):
        for change in [dict(quote='Wrong'),dict(alternative='repeat visits'),dict(confidence='certain'),dict(assumption=' '),dict(verdict='buy')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(NOTE | change,Q)

    def test_direction_and_rival(self):
        from gap_thesis461 import assess
        bear = NOTE | dict(driver='temporary', rival='durable', metric='retention', falsifier='above', confidence='high')
        self.assertEqual(assess('bear',bear,Q)['effective_confidence'],'low')
        for change in [dict(falsifier='below'),dict(rival='temporary'),dict(metric='sales')]:
            with self.assertRaises(ValueError):
                assess('bear',bear | change,Q)
        with self.assertRaises(ValueError):
            assess('bull',bear,Q)
