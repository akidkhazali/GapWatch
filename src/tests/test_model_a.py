"""Synthetic fixtures only; never historical evaluation data."""
from typing import Any
import unittest
import numpy as np
import gap_model_a as m

class RidgeTests(unittest.TestCase):
    def test_train_scaler_and_tie_refit(self):
        x = np.array([[0., 1.], [2., 1.]])
        fit = m.fit_ridge(x, np.zeros(2), 1)
        np.testing.assert_equal(fit['mean'], [1, 1])
        np.testing.assert_equal(fit['scale'], [1, 1])
        model, scores = m.tune_refit(x, np.zeros(2), x + 10, np.zeros(2))
        self.assertEqual(model['alpha'], 100)
        np.testing.assert_equal(model['mean'], [6, 6])
        self.assertEqual(len(scores), 5)

def fixture(day='2026-11-30', symbol='ABC') -> dict[str, Any]:
    quotes = []
    for price, stamp in [(102, '14:29:59.999999999'), (103, '15:00:00'),
                         (200, '14:29:59'), (201, '15:00:00')]:
        quotes.append(dict(close=price, bid=price-.01, ask=price+.01,
                           quote_time=f'{day}T{stamp}Z'))
    return dict(day=day, symbol=symbol, previous_close=100, split_ratio=1,
                volume=99, quotes=quotes)


class RowTests(unittest.TestCase):
    def test_features_target_and_quote_boundary(self):
        r = fixture()
        out, missing = m.prepare([r])
        self.assertEqual(missing, [])
        self.assertAlmostEqual(out[0]['x'][0], .02)
        self.assertAlmostEqual(out[0]['x'][1], np.log(100))
        self.assertAlmostEqual(out[0]['y'], 103/102-201/200)
        r['quotes'][0]['quote_time'] = '2026-11-30T14:30:00Z'
        self.assertEqual(len(m.prepare([r])[1]), 1)
        r['quotes'][0]['quote_time'] = '2026-11-30T14:27:59.999999999Z'
        self.assertEqual(len(m.prepare([r])[1]), 1)
        r['quotes'][0]['quote_time'] = '2026-11-30T14:28:00Z'
        self.assertEqual(len(m.prepare([r])[0]), 1)

    def test_missing_spread_not_missing_gross_and_split(self):
        r = fixture()
        r['split_ratio'] = 2
        r['quotes'][0].pop('bid')
        out, _ = m.prepare([r])
        self.assertAlmostEqual(out[0]['x'][0], 1.04)
        self.assertFalse(out[0]['spreads'])
        r['volume'] = -1
        self.assertEqual(len(m.prepare([r])[1]), 1)
        with self.assertRaises(ValueError):
            m.prepare([fixture(), fixture()])

class EvaluationTests(unittest.TestCase):
    def test_matched_net_and_zero_abstention(self):
        raw = [fixture('2026-11-30'), fixture('2026-12-01')]
        raw[1]['quotes'][0].pop('bid')
        rows, _ = m.prepare(raw)
        report = m.evaluate(rows, [0., 1.], [r['day'] for r in rows], draws=30)
        self.assertEqual(report['gross_rows'], 2)
        self.assertEqual(report['net_rows'], 1)
        self.assertEqual(report['net_missing_rows'], 1)
        self.assertEqual(report['sessions'][0]['ridge']['net_2'], 0)
        self.assertEqual(report['sessions'][1]['ridge']['net_2'], None)
        self.assertAlmostEqual(report['sessions'][0]['continuation']['net_0'] -
                               report['sessions'][0]['continuation']['net_2'], .0008)
        self.assertIsNone(report['paired_ci']['gross']['ridge_minus_fade']['ci95'])

    def test_equal_sessions_and_paired_blocks(self):
        raw = [fixture('2026-11-30', str(i)) for i in range(4)] + [fixture('2026-12-01')]
        rows, _ = m.prepare(raw)
        rows[-1]['y'] = .1
        result = m.evaluate(rows, [1]*5, ['2026-11-30', '2026-12-01'])
        self.assertAlmostEqual(result['means']['ridge']['gross'], (rows[0]['y']+.1)/2)
        ci = m.block_ci(np.arange(10, dtype=float), draws=100, seed=7)
        self.assertEqual(ci, m.block_ci(np.arange(10, dtype=float), draws=100, seed=7))
        self.assertEqual(ci['block_sessions'], 5)
        self.assertEqual(ci['mean'], 4.5)


class WorkflowTests(unittest.TestCase):
    def test_development_refuses_gate_week_and_roster_leakage(self):
        roster: dict[str, Any] = dict(week='2026-11-30', ranking_sessions=m.sessions('2026-10-01', '2026-11-27')[-20:],
                      ranking={str(i): 100-i for i in range(100)})
        m.validate_roster(roster, '2026-11-30')
        roster['ranking_sessions'][-1] = '2026-11-30'
        with self.assertRaises(ValueError):
            m.validate_roster(roster, '2026-11-30')
        with self.assertRaises(ValueError):
            m.check_development_days(['2026-12-14'])
        with self.assertRaises(ValueError):
            m.check_development_days(['2026-09-01'])

    def test_gate_requires_full_actual_quotes(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises((ValueError, FileNotFoundError)):
                m.verify_gate(Path(tmp))

    def test_gate_requires_spreads_at_every_stock_and_spy_cutoff(self):
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        stamp = Mock(wraps=m.pd.Timestamp)
        stamp.now.return_value = m.pd.Timestamp('2026-12-19', tz='America/New_York')
        clock = SimpleNamespace(Timestamp=stamp, Timedelta=m.pd.Timedelta)
        roster: dict[str, Any] = dict(week='2026-12-14',
                      ranking_sessions=m.sessions('2026-10-20', '2026-12-11')[-20:],
                      ranking={str(i): 100-i for i in range(100)})

        def snapshots(day, missing=None):
            out = {t: {} for t in ('09:30', '10:00')}
            for symbol in [*roster['ranking'], 'SPY']:
                for cutoff in out:
                    q = dict(close=100., bid=99., ask=101., quote_time=day +
                             ('T14:29:59Z' if cutoff == '09:30' else 'T15:00:00Z'))
                    if missing and cutoff == missing[1] and (symbol == 'SPY') == (missing[0] == 'SPY'):
                        if missing[2] in ('bid', 'ask'):
                            q.pop(missing[2])
                        elif missing[2] == 'crossed':
                            q['bid'] = 102.
                        elif missing[2] == 'nonfinite':
                            q['ask'] = float('inf')
                        elif missing[2] == 'zero':
                            q['bid'] = 0.
                        else:
                            q['close'] = 100.5
                    out[cutoff][symbol] = q
            return out

        with patch.object(m, 'pd', clock), patch.object(m, 'read_json', return_value=roster):
            with patch.object(m, 'cached_quotes', side_effect=lambda root, day, symbols: snapshots(day)):
                self.assertEqual(m.verify_gate(Path('synthetic-only'))['joined'], 500)
            for leg in ('stock', 'SPY'):
                for cutoff in ('09:30', '10:00'):
                    for field in ('bid', 'ask', 'crossed', 'nonfinite', 'zero', 'midpoint_mismatch'):
                        with self.subTest(leg=leg, cutoff=cutoff, field=field):
                            with patch.object(m, 'cached_quotes', side_effect=lambda root, day, symbols: snapshots(day, (leg, cutoff, field))):
                                with self.assertRaisesRegex(ValueError, 'Coverage gate failed: 0/500'):
                                    m.verify_gate(Path('synthetic-only'))

    def test_development_loader_is_offline_and_fixed_inputs(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                m.development(Path(tmp), Path(tmp)/'out.json')
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_formal_synthetic_end_to_end_and_once_lock(self):
        import tempfile, json
        from pathlib import Path
        from hashlib import sha256
        from unittest.mock import patch
        from datetime import date, timedelta
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            days = m.sessions('2026-01-05', '2026-10-30')
            self.assertEqual([len(m.sessions(a, b)) for a, b in [('2026-01-05','2026-06-30'), ('2026-07-01','2026-08-31'), ('2026-09-01','2026-10-30')]], [122,43,43])
            evidence = root/'review.txt'
            evidence.write_text('SYNTHETIC TEST ONLY')
            ref = dict(path=evidence.name, sha256=sha256(evidence.read_bytes()).hexdigest())
            manifest: dict[str, Any] = dict(schema='gapwatch-model-a-v1', historical_membership_review=ref,
                            ticker_mapping_review=ref, days={})
            for day in days:
                week = date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday())
                roster: dict[str, Any] = dict(week=str(week), ranking_sessions=m.sessions(str(week-timedelta(days=50)), str(week-timedelta(days=1)))[-20:], ranking={str(i):100-i for i in range(100)})
                (root/f'liquid100-{week}.json').write_text(json.dumps(roster))
                rows = [fixture(day, str(i)) for i in range(100)]
                # Localize exact cutoffs across daylight saving time.
                for row in rows:
                    for i, q in enumerate(row['quotes']):
                        t = m.pd.Timestamp(day+(' 09:29:59' if i%2==0 else ' 10:00'), tz='America/New_York')
                        q['quote_time'] = t.isoformat()
                path = root/f'{day}.json'
                path.write_text(json.dumps(rows))
                pages=[dict(quotes={},next_page_token=None)]
                pagehash=sha256(json.dumps(pages,sort_keys=True).encode()).hexdigest()
                (root/'source-pages').mkdir(exist_ok=True)
                (root/'source-pages'/f'{pagehash}.json').write_text(json.dumps(pages))
                manifest['days'][day] = dict(path=path.name, sha256=sha256(path.read_bytes()).hexdigest(), pull_complete=True, sources=[dict(terminal_page=True,pages=1,payload_sha256=pagehash)])
            path = root/'manifest.json'
            path.write_text(json.dumps(manifest))
            with patch.object(m, 'verify_gate', return_value={'joined':500}):
                result = m.formal(root, path, root/'out.json', True)
                self.assertEqual(result['train_rows'], 12200)
                self.assertEqual(result['validation_rows'], 4300)
                self.assertEqual(result['evaluation']['gross_rows'], 4300)
                self.assertTrue((root/'model-a-final-opened.json').exists())
                with self.assertRaises(FileExistsError):
                    m.formal(root, path, root/'again.json', True)

    def test_formal_requires_authorization_before_any_reads(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'authorize'):
                m.formal(Path(tmp), Path(tmp)/'missing.json', Path(tmp)/'out.json', False)


if __name__ == '__main__':
    unittest.main()
