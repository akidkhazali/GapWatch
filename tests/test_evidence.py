import unittest
from test_sales_guidance import OLD, NEW, OPEN
from importlib.util import find_spec


class Evidence(unittest.TestCase):
    def test_card(self):
        self.assertIsNotNone(find_spec('gap_evidence'))
        from gap_evidence import card
        html = card(OLD, NEW, OPEN)
        for value in ['+0.70', 'raised', 'narrowed', OLD[2], NEW[2], OPEN.isoformat(),
                      'Increase 4.8% to 5.1%', 'Increase 3.75% to 4.75%', 'constant currency']:
            self.assertIn(value, html)

    def test_withheld(self):
        from gap_evidence import card
        html = card(None, NEW, OPEN)
        self.assertIn('Withheld', html)
        self.assertNotIn(NEW[2], html)

