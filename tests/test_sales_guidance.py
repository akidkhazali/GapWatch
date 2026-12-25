from datetime import datetime
from pathlib import Path
import unittest
import gap_guidance as g

BASE = 'https://www.sec.gov/Archives/edgar/data/104169/'
FIX = Path(__file__).parent / 'fixtures' / 'edgar'
OLD = ((FIX / 'wmt-q2.extract.md').read_text(encoding='utf8'),
       '2024-08-15T06:59:32-04:00', BASE+'000010416924000131/earningsreleasefy25q2.htm')
NEW = ((FIX / 'wmt-q3.extract.md').read_text(encoding='utf8'),
       '2024-11-19T06:59:42-05:00', BASE+'000010416924000170/earningsreleasefy25q3.htm')
OPEN = datetime.fromisoformat('2024-11-19T09:30:00-05:00')


class SalesTest(unittest.TestCase):
    def test_replay(self):
        self.assertTrue(hasattr(g, 'compare_walmart_sales'))
        r = g.compare_walmart_sales(OLD, NEW, OPEN)
        self.assertEqual((r['change'], r['width_change'], r['revision_pp']),
                         ('raised', 'narrowed', '0.70'))
        for key, doc, bounds in [('prior', OLD, ['3.75','4.75']), ('current', NEW, ['4.8','5.1'])]:
            self.assertEqual(r[key]['source'], doc[2])
            self.assertEqual(r[key]['range_pct'], bounds)

    def test_unknown(self):
        for text in [NEW[0].replace('Increase 4.8% to 5.1%', ''), NEW[0].replace('(cc)', ''),
                     NEW[0].replace('3.75%', '3.76%'), NEW[0]+'\n'+NEW[0].splitlines()[3]]:
            self.assertEqual(g.compare_walmart_sales(OLD, (text,*NEW[1:]), OPEN)['change'], 'unknown')

    def test_cutoff_and_missing_prior(self):
        self.assertEqual(g.compare_walmart_sales(None, NEW, OPEN)['change'], 'unknown')
        self.assertEqual(g.compare_walmart_sales(OLD, NEW, datetime.fromisoformat(NEW[1]))['change'], 'unknown')

    def test_changed_input(self):
        doc = (NEW[0].replace('4.8% to 5.1%', '1% to 3%'), *NEW[1:])
        r = g.compare_walmart_sales(OLD, doc, OPEN)
        self.assertEqual((r['change'], r['width_change'], r['revision_pp']), ('lowered','widened','-2.25'))

