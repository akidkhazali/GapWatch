import unittest
from gap_event_prices import collect
from gap_event_returns import calculate


def provider(kind, params):
    if kind == 'quotes':
        day = params['start'][:10]
        time = '09:29:59' if '09:28' in params['start'] else '10:00:00'
        point = dict(t=day+'T'+time+'-05:00',bp=99,ap=101,bs=1,**{'as':1})
    else:
        point = dict(t=params['start'],c=100,h=101,l=99,v=100)
    yield {kind:{s:[point.copy()] for s in ('WMT','SPY')}, 'next_page_token':None}


def replay(x, key='D20'):
    return calculate(x,x['clock'],x['clock'][key],{'WMT':[], 'SPY':[]})


class Integrity(unittest.TestCase):
    def test_saved_quote(self):
        for bad in [{'t':'2024-11-19T09:27:59.999999999-05:00'}, {'bs':0}, {'t':'2024-11-19T09:30:00-05:00'}]:
            x = collect(provider)
            x['selected']['preopen_exclusive']['SPY'].update(bad)
            r = replay(x)
            self.assertEqual([k for k,v in r.items() if 'status' in v], ['overnight','opening'])

    def test_bar(self):
        for bad in [{'v':0}, {'t':'2024-11-24T05:00Z'}, {'c':102}]:
            x = collect(provider)
            x['selected']['D5']['WMT'].update(bad)
            self.assertEqual(replay(x)['D5'], {'status':'invalid endpoint'})

    def test_future_and_missing(self):
        x = collect(provider)
        before = replay(x,'morning')
        del x['selected']['D1']['SPY']
        self.assertEqual(before,replay(x,'morning'))
        self.assertEqual(before['D1'],{'status':'pending'})
        self.assertEqual(replay(x)['D1'],{'status':'invalid endpoint'})
