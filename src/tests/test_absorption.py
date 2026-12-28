import unittest
from importlib.util import find_spec


class Replay(unittest.TestCase):
    def test_stages(self):
        self.assertIsNotNone(find_spec('gap_absorption'))
        from gap_absorption import stages, render
        data = stages()
        self.assertEqual([sum('adjusted_pp' in r for r in stage.values()) for stage in data], [1,2,3,4,5])
        self.assertEqual(data[0]['D1'], {'status':'pending'})
        self.assertEqual(data[-1]['D1']['adjusted_pp'], 4)
        self.assertIn('Synthetic',render())
