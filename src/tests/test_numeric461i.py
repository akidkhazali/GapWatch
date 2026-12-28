import unittest
from gap_numeric461i import evaluate, growth

Q='Q3 FY25 revenue grew 5.5% rounded (5.46%). US ex-fuel 13-week comps rose 5.3%, transactions 3.1%, ticket 2.1%.'

class Numeric(unittest.TestCase):
    def test_direction(self):
        for a,b,expected in [('3.1','2.1',[False,True]),('2.1','3.1',[True,False]),('2.1','2.1',[False,False]),('-1','-2',[False,True])]:
            q=Q.replace('transactions 3.1','transactions '+a).replace('ticket 2.1','ticket '+b)
            out=evaluate(q,['Ticket growth exceeded transaction growth.', 'Transactions grew one percentage point faster than ticket.','Pricing drove sales.'])
            self.assertEqual(out['checks'],expected+[None])

    def test_enforce(self):
        from gap_numeric461i import enforce
        note=dict(quote=Q,decisions=['keep_high','withdraw_medium'])
        claims=['Ticket growth exceeded transaction growth.','Loyalty caused growth.']
        self.assertEqual(enforce(Q,claims,note)['effective'],['withdraw_low','withdraw_medium'])
        self.assertEqual(note['decisions'][0],'keep_high')
        with self.assertRaises(ValueError): enforce(Q,claims,note|dict(quote='wrong'))

    def test_comps(self):
        self.assertEqual(evaluate(Q,['US ex-fuel comps grew 5.3%.','US ex-fuel comps grew 5.5%.'])['checks'],[True,False])

    def test_scope(self):
        for invalid in ['13-month','52-week','13-week US inclusive']:
            with self.assertRaises(ValueError): evaluate(Q.replace('13-week',invalid),[])
        with self.assertRaises(ValueError): evaluate(Q.replace('3.1','NaN'),[])

    def test_growth(self):
        self.assertEqual(growth('90','100'),-10)
        for base in ['0','-1','NaN']:
            with self.assertRaises(ValueError): growth('10',base)
