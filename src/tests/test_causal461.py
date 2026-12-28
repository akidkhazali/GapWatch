import unittest
from gap_thesis461 import chain

class Causal(unittest.TestCase):
    def test_independent(self):
        self.assertIn('could',chain('durable','price advantage'))
        self.assertIn('could',chain('temporary','seasonal demand'))

    def test_reject(self):
        for cause in ('Increased transactions could lead to more frequent visits','seasonal demand','not a price advantage'):
            with self.assertRaises(ValueError):
                chain('durable',cause)
