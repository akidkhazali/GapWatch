import unittest
from gap_news_development import join

class JoinTest(unittest.TestCase):
    def test_only_completed_search_can_supply_zero(self):
        labels = [dict(day='2026-11-23', symbol=s, y=.01) for s in ('A','B','C')]
        mapping = {(labels[0]['day'], s): str(i) for i,s in enumerate(('A','B'),1)}
        coverage = {('2026-11-23','1'): dict(complete=True, events=[], start='2026-11-20T16:00:00-05:00', cutoff='2026-11-23T09:30:00-05:00'),
                    ('2026-11-23','2'): dict(complete=False, events=[])}
        rows, counts = join(labels, mapping, coverage)
        self.assertEqual([r['saved_exhibit_count'] for r in rows], [0])
        self.assertEqual(counts, dict(eligible_labels=3, joined=1, verified_zero=1, missing_mapping=1, incomplete_coverage=1))
