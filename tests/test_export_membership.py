import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import export_archive


class ExportMembershipTests(unittest.TestCase):
    def test_october_six_replaces_psky_without_keeping_wbd(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'membership.csv').write_text(
                'date,tickers\n2026-08-18,"PSKY,WBD,CTVA"\n', encoding='utf-8'
            )
            with patch.object(export_archive, 'ROOT', root):
                book = export_archive.membership()
        self.assertEqual(book['2026-10-01'] & {'PSKY', 'SKYD', 'WBD'}, {'PSKY', 'WBD'})
        self.assertEqual(book['2026-10-06'] & {'PSKY', 'SKYD', 'WBD', 'TWLO', 'CTVA', 'VYLR'},
                         {'SKYD', 'TWLO', 'VYLR'})
