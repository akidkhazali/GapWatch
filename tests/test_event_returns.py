import unittest
from importlib.util import find_spec
from gap_event_clock import timeline


def sample() -> dict:
    clock = timeline('2024-11-19T06:59:42-05:00')
    keys = ['C0','preopen_exclusive','morning','D1','D5','D20']
    rows = {}
    for k,a,b in zip(keys,[100,110,121,120,132,145.2],[100,100,105,110,110,121]):
        def price(x):
            return {'bp':x,'ap':x} if k in keys[1:3] else {'c':x}
        rows[k] = {'WMT':price(a),'SPY':price(b)}
    return dict(clock=clock,selected=rows,synthetic=True)


class Returns(unittest.TestCase):
    def test_synthetic(self):
        self.assertIsNotNone(find_spec('gap_event_returns'))
        from gap_event_returns import calculate
        x = sample()
        result = calculate(x,x['clock'], '2025-01-01T00:00Z', {'WMT':[], 'SPY':[]})
        self.assertEqual([r['adjusted_pp'] for r in result.values()], [10,5,10,10,11])
        self.assertEqual(result['D20']['stock_pct'],21)
        self.assertEqual(result['D20']['benchmark_pct'],10)

    def test_availability_and_missing(self):
        from gap_event_returns import calculate
        x = sample()
        x['selected']['preopen_exclusive']['SPY'] = None
        result = calculate(x,x['clock'],x['clock']['morning'],{'WMT':[], 'SPY':[]})
        self.assertEqual(result['D1'], {'status':'pending'})
        self.assertEqual(result['overnight'], {'status':'invalid endpoint'})
        self.assertEqual(calculate(x,x['clock'],x['clock']['D1'],{'WMT':[], 'SPY':[]})['D1']['adjusted_pp'],10)

    def test_actions(self):
        from gap_event_returns import calculate
        x = sample()
        x['selected']['D5']['WMT']['c'] = 66
        actions = {'WMT':[('2024-11-21T09:30-05:00','split',2)], 'SPY':[]}
        self.assertEqual(calculate(x,x['clock'],x['clock']['D20'],actions)['D5']['adjusted_pp'],10)
        self.assertEqual(calculate(x,x['clock'],x['clock']['D20'],{})['D5'],{'status':'unverified actions'})

