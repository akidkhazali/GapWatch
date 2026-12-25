"""Offline Model B development fit; features are filing count and recency only."""
from datetime import datetime
import json
from pathlib import Path

import numpy as np

ALPHA = 1.0


def _arrays(rows):
    keys, features, labels = [], [], []
    for row in rows:
        at = datetime.fromisoformat(row['cutoff'])
        if at.utcoffset() is None:
            raise ValueError('Cutoff must be timezone-aware')
        key = (at.date(), str(row['cik']).lstrip('0'))
        count, age = row['saved_exhibit_count'], row['minutes_since_latest']
        if type(count) is not int or count < 0 or (age is None) != (count == 0):
            raise ValueError('Invalid filing count or recency')
        if age is not None and (not np.isfinite(age) or age <= 0):
            raise ValueError('Recency must be positive and finite')
        keys.append(key)
        features.append([np.log1p(count), np.log1p(age) if age is not None else 0.0])
        labels.append(float(row['target']))
    if not keys or len(set(keys)) != len(keys) or not np.isfinite(labels).all():
        raise ValueError('Need unique issuer-sessions with finite targets')
    return keys, np.array(features), np.array(labels)


def evaluate(train, score):
    train_keys, x, y = _arrays(train)
    score_keys, z, actual = _arrays(score)
    if max(day for day, _ in train_keys) >= min(day for day, _ in score_keys):
        raise ValueError('All scoring sessions must follow training sessions')
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    x = (x - center) / scale
    intercept = y.mean()
    weights = np.linalg.solve(x.T @ x + ALPHA * np.eye(x.shape[1]), x.T @ (y - intercept))
    predicted = intercept + ((z - center) / scale) @ weights
    return {'alpha': ALPHA, 'train_rows': len(train_keys), 'score_rows': len(score_keys),
            'model': {'center': center.tolist(), 'scale': scale.tolist(),
                      'intercept': float(intercept), 'weights': weights.tolist()},
            'mse': float(np.mean((actual - predicted)**2)),
            'train_mean_baseline_mse': float(np.mean((actual - intercept)**2)),
            'predictions': [{'session': str(day), 'cik': cik, 'prediction': float(p)}
                            for (day, cik), p in zip(score_keys, predicted, strict=True)]}


def smoke():
    from gap_news_mvp import morning_features

    fixture = Path(__file__).parent / 'tests/fixtures/edgar'
    manifest = json.loads((fixture / 'gm-morning.json').read_text(encoding='utf-8'))
    documents = [(d['accepted_at'], d['url'], fixture / d['path']) for d in manifest['documents']]
    feature = morning_features(manifest['cik'], datetime.fromisoformat(manifest['start']),
                               datetime.fromisoformat(manifest['cutoff']), documents)
    train = [dict(cik=str(i + 1), cutoff='2024-10-21T09:30:00-04:00',
                  saved_exhibit_count=count, minutes_since_latest=age, target=target)
             for i, (count, age, target) in enumerate([(0, None, -.01), (1, 60, .01), (2, 180, .02)])]
    score = [dict(feature, target=.01), dict(train[0], cutoff=feature['cutoff'], target=-.01)]
    return {'scope': 'engineering smoke only: synthetic labels and training rows; one saved SEC feature row',
            **evaluate(train, score)}


if __name__ == '__main__':
    print(json.dumps(smoke(), indent=2))
