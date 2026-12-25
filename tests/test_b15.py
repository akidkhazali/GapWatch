import unittest
from datetime import datetime, timedelta
from test_sales_guidance import OLD, NEW, OPEN, FIX
from gap_evidence import card
from gap_guidance import compare_walmart_sales, compare, extract_walmart_eps, extract_gm_eps


class FailureCases(unittest.TestCase):
    def withheld(self, doc, cutoff=OPEN):
        result = compare_walmart_sales(OLD, doc, cutoff)
        self.assertEqual(result['change'], 'unknown')
        page = card(OLD, doc, cutoff)
        self.assertIn('Withheld', page)
        self.assertNotIn('Midpoint revision', page)
        self.assertNotIn(NEW[2], page)
        return page

    def test_future_malformed_hidden(self):
        cutoff = datetime.fromisoformat(NEW[1])-timedelta(seconds=1)
        self.assertEqual(self.withheld(NEW, cutoff), self.withheld(('broken', *NEW[1:]), cutoff))

    def test_malformed(self):
        for doc in [(None,*NEW[1:]), (NEW[0], 'secret-marker', NEW[2]), None]:
            with self.subTest():
                self.assertNotIn('secret-marker', self.withheld(doc))

    def test_tables(self):
        for before, after in [('FY 2025','FY 2026'), ('Increase 4.8% to 5.1%', ''),
                              ('3.75%', '3.65%'), ('4.8%', '8%'), ('(cc)', '(reported)')]:
            with self.subTest(before=before):
                self.withheld((NEW[0].replace(before, after), *NEW[1:]))

    def test_flowserve(self):
        text = (FIX/'fls-q2.extract.md').read_text(encoding='utf8')
        url = 'https://sec.gov/Archives/edgar/data/0000030625/000119312524187742/d851532dex991.htm'
        for parser in (extract_walmart_eps, extract_gm_eps):
            row = parser(text, '2024-07-29T16:00:00-04:00', url)
            self.assertIsNone(row)
            self.assertEqual(compare(row, [], OPEN)['change'], 'unknown')
        self.withheld((text,*NEW[1:]))
