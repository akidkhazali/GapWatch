import unittest
from coverage_pilot import midpoint

class HoldoutTest(unittest.TestCase):
    def test_open_timestamp_is_excluded_from_preopen_snapshot(self):
        t = '2026-12-07T14:30:00Z'
        quote = {'t': t, 'bp': 99, 'ap': 101, 'bs': 1, 'as': 1}
        self.assertIsNone(midpoint([quote], t, strict=True))
        self.assertEqual(midpoint([quote], t)['close'], 100)
