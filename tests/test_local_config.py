import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gapwatch import alpaca_keys


class LocalConfigTest(unittest.TestCase):
    def test_reads_local_file_with_environment_override(self):
        with tempfile.TemporaryDirectory(dir=os.getenv('TMPDIR')) as root:
            folder = Path(root) / 'GapWatch'
            folder.mkdir()
            (folder / '.env').write_text('# Test settings\nAPCA_API_KEY_ID=file-id\nAPCA_API_SECRET_KEY="file-secret"\n', encoding='utf-8-sig')
            with patch.dict(os.environ, {'LOCALAPPDATA': root, 'APCA_API_KEY_ID': 'env-id'}, clear=True):
                self.assertEqual(alpaca_keys(), {'APCA_API_KEY_ID': 'env-id', 'APCA_API_SECRET_KEY': 'file-secret'})

    def test_missing_file_is_optional(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(alpaca_keys(), {'APCA_API_KEY_ID': None, 'APCA_API_SECRET_KEY': None})
