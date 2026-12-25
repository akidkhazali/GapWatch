"""Offline challenge cases for the existing, issuer-specific parser."""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from gap_guidance import extract_walmart_eps, extract_gm_eps

CASES = [
    ('fls-q2', 'https://sec.gov/Archives/edgar/data/0000030625/000119312524187742/d851532dex991.htm',
     '2024-07-29T16:00:00-04:00', 'extracted', 'Adjusted EPS revised from $2.50–$2.70 to $2.60–$2.75.'),
    ('ups-q2', 'https://sec.gov/Archives/edgar/data/0001090727/000109072724000041/exhibit991-earningspressre.htm',
     '2024-07-23T09:30:00-04:00', 'unknown', 'Reported quarterly EPS is not full-year EPS guidance.'),
]

if __name__ == '__main__':
    correct = 0
    for name, url, date, expected, reason in CASES:
        # Date supplies a timezone-aware placeholder to the layout adapters.
        # This is a document extraction check, not an availability check.
        text = Path(__file__).with_name(f'{name}.extract.md').read_text(encoding='utf-8')
        row = extract_walmart_eps(text, date, url) or extract_gm_eps(text, date, url)
        actual = 'unknown' if row is None else 'extracted'
        correct += actual == expected
        print(f'{name}: expected={expected}; actual={actual}; {reason}\n  {url}')
    print(f'{correct}/{len(CASES)} challenge labels matched; not a performance estimate.')
