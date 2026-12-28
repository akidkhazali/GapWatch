import unittest
import gap_senior461q as q

class Target(unittest.TestCase):
    def test_path(self):
        self.assertEqual(set(q.packet_ids({'a':{'b':'text'}})), {'a.b'})

    def test_number(self):
        self.assertTrue(q.quantity('up ten percent'))
        self.assertFalse(q.quantity('next quarter'))
