import unittest
from datetime import datetime
from gap_guidance import Guidance, compare


class GuidanceTest(unittest.TestCase):
    def test_comparison_requires_eligible_matching_prior(self):
        key = ('104169', 'FY2025', 'adjusted EPS', 'USD/share')
        prior = Guidance(key, '2024-08-15T06:59:32-04:00', '$2.35 to $2.43', 'prior source')
        current = Guidance(key, '2024-11-19T06:59:42-05:00', '$2.42 to $2.47', 'current source')
        cutoff = datetime.fromisoformat('2024-11-19T09:30:00-05:00')
        result = compare(current, [prior], cutoff)
        self.assertEqual(result['change'], 'raised')
        self.assertEqual(result['prior']['source'], 'prior source')
        self.assertEqual(compare(current, [], cutoff)['change'], 'unknown')
        self.assertEqual(compare(current, [prior], datetime.fromisoformat(current.accepted_at))['change'], 'unknown')
        rival = Guidance(('other', *key[1:]), prior.accepted_at, prior.text, prior.source)
        self.assertEqual(compare(current, [rival], cutoff)['change'], 'unknown')
        conflict = Guidance(key, prior.accepted_at, '$1.00 to $2.00', 'conflicting source')
        self.assertEqual(compare(current, [prior, conflict], cutoff)['change'], 'unknown')
