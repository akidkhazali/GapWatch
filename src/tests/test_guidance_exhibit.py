from datetime import datetime
from pathlib import Path
import unittest

from gap_guidance import compare, extract_walmart_eps, extract_gm_eps


def _check_gm_exhibits():
    base = 'https://www.sec.gov/Archives/edgar/data/1467858/'
    q2, q3 = [(FIX / f'gm-q{i}.extract.md').read_text(encoding='utf-8') for i in (2, 3)]
    prior = extract_gm_eps(q2, '2024-07-23T07:13:18-04:00', base+'000146785824000100/gmq22024pressreleaseandfin.htm')
    now = extract_gm_eps(q3, '2024-10-22T07:26:32-04:00', base+'000146785824000115/gmq32024pressreleaseandfin.htm')
    cutoff = datetime.fromisoformat('2024-10-22T09:30:00-04:00')
    result = compare(now, [prior], cutoff)
    assert result['change'] == 'raised'
    assert result['current']['text'] == '$10.00 - $10.50'
    assert result['prior']['text'] == '$9.50 - $10.50'
    assert compare(now, [], cutoff)['change'] == 'unknown'
    assert extract_gm_eps(q3.replace('$10.00 - $10.50', ''), now.accepted_at, now.source) is None
    assert extract_gm_eps(q3+'\n'+q3, now.accepted_at, now.source) is None

FIX = Path(__file__).parent / 'fixtures' / 'edgar'
BASE = 'https://www.sec.gov/Archives/edgar/data/104169/'


class ExhibitTest(unittest.TestCase):
    def test_gm_exhibits(self):
        _check_gm_exhibits()

    def test_saved_exhibits_to_comparison(self):
        q2 = (FIX / 'wmt-q2.extract.md').read_text(encoding='utf-8')
        q3 = (FIX / 'wmt-q3.extract.md').read_text(encoding='utf-8')
        prior = extract_walmart_eps(q2, '2024-08-15T06:59:32-04:00', BASE + '000010416924000131/earningsreleasefy25q2.htm')
        now = extract_walmart_eps(q3, '2024-11-19T06:59:42-05:00', BASE + '000010416924000170/earningsreleasefy25q3.htm')
        cutoff = datetime.fromisoformat('2024-11-19T09:30:00-05:00')
        result = compare(now, [prior], cutoff)
        self.assertEqual(result['change'], 'raised')
        self.assertEqual(result['current']['text'], '$2.42 to $2.47')
        self.assertEqual(result['prior']['text'], '$2.35 to $2.43')
        self.assertEqual(compare(now, [], cutoff)['change'], 'unknown')
        self.assertIsNone(extract_walmart_eps(q3, '2024-11-18T06:59:42-05:00', now.source))
        self.assertIsNone(extract_walmart_eps(q3 + '\n' + q3, now.accepted_at, now.source))
        self.assertIsNone(extract_walmart_eps(q3.replace('$2.42 to $2.47', 'Not provided'), now.accepted_at, now.source))
