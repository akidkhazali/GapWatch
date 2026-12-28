import unittest
from gap_model_b import evaluate


def row(day, cik, count, target):
    return dict(cutoff=day+'T09:30:00-05:00', cik=cik, saved_exhibit_count=count,
                minutes_since_latest=60 if count else None, target=target)


class ModelBTest(unittest.TestCase):
    def test_fit_and_chronological_score(self):
        train = [row('2024-11-04', '1', 0, -.01), row('2024-11-04', '2', 1, .01)]
        score = [row('2024-11-05', '1', 0, -.01), row('2024-11-05', '2', 1, .01)]
        result = evaluate(train, score)
        self.assertGreater(result['predictions'][1]['prediction'], result['predictions'][0]['prediction'])
        changed = [dict(r, target=99) for r in score]
        self.assertEqual(result['predictions'], evaluate(train, changed)['predictions'])
        with self.assertRaises(ValueError):
            evaluate(train, train)
