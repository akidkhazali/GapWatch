import unittest
from decimal import Decimal as D
from wmt_revision import report

class Revision(unittest.TestCase):
    def test_no_prior(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from wmt_revision import ROOT
        with TemporaryDirectory() as folder:
            name='wmt_sec_nov.json'
            (Path(folder)/name).write_bytes((ROOT/name).read_bytes())
            self.assertIsNone(report(Path(folder))['FY25'])

    def test_basis_and_blank(self):
        from wmt_revision import ROOT,ranges,json
        table=json.loads((ROOT/'wmt_sec_nov.json').read_text())['guidance']
        for bad in [table.replace('(cc)',''),table.replace('$2.42 to $2.47','')]:
            with self.assertRaises(ValueError): ranges(bad,'FY 2025 as of Nov. 19, 2024')

    def test_replay(self):
        result=report()
        self.assertEqual([x['delta'] for x in result['FY25'].values()],list(map(D,['0.70','1.625','0.055'])))
        self.assertEqual(result['Q3_revenue_usd_m'],169588)
        self.assertIsNone(result['surprise'])
