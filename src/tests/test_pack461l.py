import unittest
import gap_pack461l as pack

class Pack(unittest.TestCase):
    def test_cutoff(self):
        with self.assertRaises(ValueError):
            pack.core('2024-11-19T06:59:41-05:00')
        self.assertIn('Cash',pack.core(pack.TIME)['calculations'])

    def test_blind(self):
        data=pack.core(pack.TIME)
        notes=dict(cutoff=pack.TIME,quote=data['calculations']['Growth']['text'],original={'bull':{},'bear':{}})
        assisted=pack.combine(data,notes)
        self.assertEqual(assisted.pop('unverified_drafts'),notes['original'])
        self.assertEqual(assisted,data)
        with self.assertRaises(ValueError):
            pack.combine(data,dict(notes,quote='wrong'))

