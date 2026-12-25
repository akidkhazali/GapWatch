import unittest
from importlib.util import find_spec


class Clock(unittest.TestCase):
    def test_after_close_holiday_and_short_session(self):
        from gap_event_clock import timeline
        t = timeline('2024-11-27T16:01:00-05:00')
        self.assertEqual(t['D1'], '2024-11-29T13:00:00-05:00')
        self.assertEqual(t['C0'], '2024-11-27T16:00:00-05:00')

    def test_ineligible(self):
        from gap_event_clock import timeline
        for value in ['2024-11-19T07:00', '2024-11-19T09:30-05:00','2024-11-19T16:00-05:00']:
            with self.assertRaises(ValueError):
                timeline(value)

    def test_walmart(self):
        self.assertIsNotNone(find_spec('gap_event_clock'))
        from gap_event_clock import timeline
        t = timeline('2024-11-19T06:59:42-05:00')
        self.assertEqual([t[k][:10] for k in ('C0','D1','D5','D20')],
                         ['2024-11-18','2024-11-19','2024-11-25','2024-12-17'])
