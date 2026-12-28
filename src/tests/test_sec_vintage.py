import unittest,json
from pathlib import Path
from gap_analyst import model_view

class SEC(unittest.TestCase):
    def test_reviewed(self):
        s=json.loads((Path(__file__).parent/'fixtures/wmt_sec_aug.json').read_text())
        self.assertIn('3.75%',model_view(s)['excerpts']['0'])
        s['documents']['0']+='changed'
        self.assertFalse(model_view(s)['excerpts'])
