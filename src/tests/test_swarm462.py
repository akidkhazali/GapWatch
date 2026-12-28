import unittest,json
import gap_swarm462 as s
class Swarm(unittest.TestCase):
    def test_cash(self):
        self.assertEqual(s.bridge(s.core(s.TIME)),[(4340,1.795),(6222,1.556)])
    def test_isolation(self):
        jobs=s.requests(s.core(s.TIME))
        self.assertEqual(len(jobs),4)
        self.assertEqual(len({b['messages'][1]['content'] for b in jobs.values()}),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):s.validate(dict(finding='a',limit='b',test='c',source='bad',quote='missing'),{})
