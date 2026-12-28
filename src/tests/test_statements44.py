import unittest
from gap_statements import retrieve, SOURCE

class Statements(unittest.TestCase):
    def test_periods(self):
        s=retrieve('2024-11-19T07:00:00-05:00')['usd_m']
        self.assertEqual((s['Q3']['Total revenues'],s['Oct31']['Total assets'],s['9M']['Net cash provided by operating activities']),(169588,263399,22918))
    def test_cutoff(self):
        with self.assertRaises(ValueError): retrieve('2024-11-18T16:00:00-05:00')
    def test_changed(self):
        with self.assertRaises(ValueError): retrieve('2024-11-19T07:00:00-05:00',SOURCE.read_text(encoding='utf8')+'x')
