import unittest
from gap_audit461g import audit

class Audit(unittest.TestCase):
    def test_limit(self):
        def fake(role,*args):
            if role=='auditor':
                return dict(quote='q',bull='revise',bear='accept',bull_reason='weak',bear_reason='conditional',conflict='unresolved',confidence='unexplained')
            return dict(quote='q',position='qualify',reason='unsupported',thesis='insufficient',confidence='low')
        r=audit(dict(quote='q'),fake)
        self.assertEqual([x['role'] for x in r['trace']],['auditor','bull','auditor','bull','auditor'])
        self.assertEqual(r['gate'],'unresolved')
        self.assertEqual(r['status'],'WITHHELD')

    def test_withdrawal(self):
        def fake(role,*args):
            if role=='auditor':
                return dict(quote='q',bull='revise',bear='accept',bull_reason='weak',bear_reason='conditional',conflict='none',confidence='medium')
            return dict(quote='q',position='withdraw',reason='no evidence',thesis='prior claim',confidence='low')
        r=audit(dict(quote='q'),fake)
        self.assertEqual(r['rounds'],1)
        self.assertNotIn('prior claim',str(r['current']))

    def test_bad(self):
        r=audit(dict(quote='q'),lambda *a:dict(quote='wrong'))
        self.assertEqual(len(r['trace']),1)
        self.assertEqual(r['gate'],'blocked')
