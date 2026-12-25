import unittest
from importlib.util import find_spec
import pandas as pd


class Prices(unittest.TestCase):
    def test_missing_spy(self):
        import gap_event_prices as g
        self.assertTrue(hasattr(g, 'collect'))
        def empty(endpoint, params):
            yield {endpoint: {}, 'next_page_token': None}
        self.assertFalse(any(g.collect(empty)['paired'].values()))

    def test_boundary(self):
        self.assertIsNotNone(find_spec('gap_event_prices'))
        from gap_event_prices import select
        t = pd.Timestamp('2024-11-19T09:30-05:00')
        def q(ns, ask=2):
            return dict(t=(t-pd.Timedelta(ns, 'ns')).isoformat(), bp=1, ap=ask, bs=1, **{'as':1})
        rows = [q(0), q(120000000001), q(1,.5), q(1,float('inf'))]
        self.assertIsNone(select(rows,t,True))
        self.assertEqual(select(rows+[q(2)],t,True)['t'],q(2)['t'])
        self.assertEqual(select(rows,t,False)['t'],q(0)['t'])
