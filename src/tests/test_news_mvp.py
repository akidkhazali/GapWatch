import unittest
from datetime import datetime
from pathlib import Path

from gap_news_mvp import morning_features

FIX = Path(__file__).parent / 'fixtures' / 'edgar'
BASE = 'https://www.sec.gov/Archives/edgar/data/1467858/'


class NewsMvpTest(unittest.TestCase):
    def test_saved_exhibits_produce_news_only_morning_features(self):
        documents = [
            ('2024-07-23T07:13:18-04:00', BASE + '000146785824000100/gmq22024pressreleaseandfin.htm', FIX / 'gm-q2.extract.md'),
            ('2024-10-22T07:26:32-04:00', BASE + '000146785824000115/gmq32024pressreleaseandfin.htm', FIX / 'gm-q3.extract.md'),
        ]
        start = datetime.fromisoformat('2024-10-21T16:00:00-04:00')
        cutoff = datetime.fromisoformat('2024-10-22T09:30:00-04:00')
        result = morning_features('1467858', start, cutoff, documents)
        self.assertEqual(result['saved_exhibit_count'], 1)
        self.assertEqual(result['guidance']['change'], 'raised')
        self.assertEqual(result['guidance']['prior']['source'], documents[0][1])
        self.assertEqual(morning_features('1467858', start, cutoff, documents[1:])['guidance']['change'], 'unknown')
        self.assertEqual(morning_features('1467858', start, datetime.fromisoformat(documents[1][0]), documents)['saved_exhibit_count'], 0)
