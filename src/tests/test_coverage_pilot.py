import unittest
from coverage_pilot import midpoint

class CoveragePilotTest(unittest.TestCase):
    def test_midpoint_uses_latest_valid_nonfuture_quote(self):
        rows = [dict(t='2025-02-05T13:57:59Z', bp=1, ap=2, bs=1, as_=1),
                dict(t='2025-02-05T13:59:00Z', bp=10, ap=12, bs=1, as_=1),
                dict(t='2025-02-05T13:59:59Z', bp=12, ap=10, bs=1, as_=1),
                dict(t='2025-02-05T14:00:01Z', bp=20, ap=22, bs=1, as_=1)]
        rows = [dict(q, **{'as': q['as_']}) for q in rows]
        self.assertEqual(midpoint(rows, '2025-02-05T14:00:00Z')['close'], 11)
        self.assertIsNone(midpoint(rows[:1], '2025-02-05T14:00:00Z'))
