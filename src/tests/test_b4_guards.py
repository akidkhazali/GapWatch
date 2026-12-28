import unittest
from unittest.mock import patch
from pathlib import Path
import wmt_b4 as w

class Guards(unittest.TestCase):
    def test_missing_prior(self):
        read = Path.read_text
        def missing(p,*a,**kw):
            if p.name=='wmt-q2.extract.md': raise FileNotFoundError
            return read(p,*a,**kw)
        with patch.object(Path,'read_text',missing), self.assertRaisesRegex(ValueError,'prior guidance'):
            w.replay('D1')

    def test_unreviewed(self):
        import io, contextlib
        out=io.StringIO()
        with patch.object(w,'replay',return_value=(3,1,{'L':0,'U':1})), contextlib.redirect_stdout(out):
            w.show('D1')
        self.assertIn('WITHHELD: unsupported valuation assumptions',out.getvalue())
        self.assertNotIn('Raw distance',out.getvalue())
