"""Synthetic engineering fixtures; never real historical coverage."""
import json
from pathlib import Path
import tempfile
from typing import Any
import unittest
from unittest.mock import patch
import gap_model_a as model


class BackfillTests(unittest.TestCase):
    def test_offline_missing_is_incomplete_and_restart_skips_verified(self):
        import gap_backfill as backfill
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            days = ['2026-11-23', '2026-11-24']
            calls = []
            def source(day):
                calls.append(day)
                if day == days[1]:
                    raise FileNotFoundError('offline cache missing')
                return {'rows': [], 'sources': [], 'provenance': 'synthetic'}
            first = backfill.collect_batch(root, days, source, batch_size=2)
            self.assertEqual(first['days'][days[0]]['status'], 'complete')
            self.assertEqual(first['days'][days[1]]['status'], 'incomplete')
            self.assertNotIn('missing_quotes', first['days'][days[1]])
            calls.clear()
            second = backfill.collect_batch(root, days, source, batch_size=1)
            self.assertEqual(calls, [days[1]])
            self.assertEqual(second['skipped_verified'], 1)
            payload = root / first['days'][days[0]]['path']
            payload.write_text('corrupt', encoding='utf8')
            calls.clear()
            backfill.collect_batch(root, days, source, batch_size=1)
            self.assertEqual(calls, [days[0]])


class ValidationTests(unittest.TestCase):
    def fixture(self):
        day = '2026-11-23'
        history = model.sessions('2026-10-01', '2026-11-22')[-20:]
        ranking = {f'S{i:03}': float(200-i) for i in range(100)}
        roster: dict[str, Any] = dict(week=day, ranking_sessions=history, ranking=ranking)
        quotes = [dict(close=100., bid=99., ask=101., quote_time=day+'T'+t+'-05:00')
                  for t in ('09:29:59.999999999', '10:00:00')]*2
        rows = [dict(day=day, symbol=s, previous_session='2026-11-20', previous_raw_close=100.,
                     split_ratio=1., premarket_volume=0., quotes=quotes) for s in ranking]
        return day, roster, rows

    def test_validator_requires_strict_spreads_and_reports_provenance(self):
        import gap_backfill as backfill
        day, roster, rows = self.fixture()
        result = backfill.validate_day(day, rows, roster)
        self.assertEqual(result['eligible'], 100)
        self.assertFalse(result['historical_provenance_verified'])
        self.assertIn('membership_evidence_missing', result['provenance_issues'])
        for field, value in [('bid', None), ('bid', 102.), ('close', 99.),
                             ('quote_time', day+'T09:30:00-05:00')]:
            changed = json.loads(json.dumps(rows))
            changed[0]['quotes'][0][field] = value
            result = backfill.validate_day(day, changed, roster)
            self.assertEqual(result['eligible'], 99)
        changed = json.loads(json.dumps(rows))
        changed[0]['previous_session'] = '2026-11-19'
        self.assertEqual(backfill.validate_day(day, changed, roster)['eligible'], 99)
        with self.assertRaises(ValueError):
            backfill.validate_day(day, rows[:-1], roster)

    def test_recomputes_ranking_and_checks_membership_evidence(self):
        import gap_backfill as backfill
        day, roster, rows = self.fixture()
        evidence: dict[str, Any] = dict(kind='point-in-time-source-evidence', effective_from=day,
            effective_to='2026-11-27', members=list(roster['ranking']),
            ticker_mapping={s:s for s in roster['ranking']},
            source_reference='synthetic test fixture, not real coverage',
            totals={d:dict(roster['ranking']) for d in roster['ranking_sessions']})
        result = backfill.validate_day(day, rows, roster, evidence=evidence)
        self.assertTrue(result['ranking_recomputed'])
        self.assertFalse(result['historical_provenance_verified'])
        evidence['totals'][roster['ranking_sessions'][0]].pop('S000')
        with self.assertRaises(ValueError):
            backfill.validate_day(day, rows, roster, evidence=evidence)

    def test_pagination_completion_and_lock(self):
        import gap_backfill as b
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with b.writer_lock(root):
                with self.assertRaises(FileExistsError):
                    with b.writer_lock(root):
                        pass
            def truncated(endpoint, params):
                yield {'bars': {}, 'next_page_token': 'more'}
            with self.assertRaises(ValueError):
                b.completed_request(truncated, 'bars', {})
            pages, proof = b.completed_request(lambda e,p: iter([{'bars': {}, 'next_page_token': None}]), 'bars', {})
            self.assertTrue(proof['terminal_page'])
            self.assertEqual(proof['pages'], 1)

    def test_synthetic_historical_adapter_terminal_evidence(self):
        import gap_backfill as b
        day, roster, rows = self.fixture()
        def provider(endpoint, params):
            symbols = params['symbols'].split(',')
            if endpoint == 'quotes':
                stamp = params['end']
                if '09:30' in stamp:
                    stamp = stamp.replace('09:30', '09:29')
                yield {'quotes': {s:[dict(t=stamp,bp=99.,ap=101.,bs=10,**{'as':10})] for s in symbols}, 'next_page_token': None}
            else:
                stamp = params['start']
                yield {'bars': {s:[dict(t=stamp,c=100.,v=10.,vw=100.)] for s in symbols}, 'next_page_token': None}
        with tempfile.TemporaryDirectory() as folder:
            result = b.provider_day(Path(folder), day, roster, provider)
            self.assertEqual(len(result['rows']),100)
            self.assertTrue(all(p['terminal_page'] for p in result['sources']))
            self.assertEqual(result['rows'][0]['split_ratio'], 1.)
            self.assertEqual(result['rows'][0]['premarket_volume'],10.)
            self.assertEqual(b.validate_day(day,result['rows'],roster)['eligible'],100)

    def test_historical_synthetic_restart_and_protected_partition(self):
        import gap_backfill as b
        day, roster, rows = self.fixture()
        day = '2026-01-05'
        roster['week'] = day
        roster['ranking_sessions'] = model.sessions('2025-11-03','2026-01-04')[-20:]
        evidence: dict[str, Any] = dict(kind='point-in-time-source-evidence',effective_from=day,effective_to='2026-01-09',
            members=list(roster['ranking']),ticker_mapping={s:s for s in roster['ranking']},
            source_reference='SYNTHETIC',totals={d:dict(roster['ranking']) for d in roster['ranking_sessions']})
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            proof = root/'evidence.json'
            proof.write_text(json.dumps(dict(schema='gapwatch-historical-evidence-v1',weeks={day:dict(roster=roster,evidence=evidence)})))
            ref = dict(path='review.txt',sha256=b.sha256(b'SYNTHETIC').hexdigest())
            (root/'review.txt').write_bytes(b'SYNTHETIC')
            data=json.loads(proof.read_text())
            data.update(historical_membership_review=ref,ticker_mapping_review=ref)
            proof.write_text(json.dumps(data))
            calls=[]
            def source(destination,d,r,request):
                calls.append(d)
                if len(calls)==1:
                    raise TimeoutError('synthetic interrupted provider')
                return dict(rows=[dict(row,day=d) for row in rows],sources=[],provenance='SYNTHETIC')
            with patch.object(model,'verify_gate',return_value=dict(expected=500,joined=450)), patch.object(b,'provider_day',side_effect=source):
                first=b.historical(root,root/'out',[day],evidence_path=proof)
                self.assertFalse(first['days'][day]['pull_complete'])
                second=b.historical(root,root/'out',[day],evidence_path=proof)
                self.assertTrue(second['days'][day]['pull_complete'])
                third=b.historical(root,root/'out',[day],evidence_path=proof)
                self.assertEqual(third['skipped_verified'],1)
                self.assertEqual(len(calls),2)
            with patch.object(model,'verify_gate',return_value={'expected':200,'joined':192}):
                with self.assertRaises(ValueError):
                    b.historical(root,root/'blocked',[day],evidence_path=proof)
            self.assertFalse((root/'blocked').exists())

    def test_formal_rejects_incomplete_provider_receipts_before_outcomes(self):
        import gap_backfill as b
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                b.admit_receipts(Path(folder), dict(sources=[dict(terminal_page=False)]))

    def test_development_offline_miss_never_fetches(self):
        import gap_backfill as backfill
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(FileNotFoundError):
                backfill.development_source(root, '2026-11-23')
            for day in ('2026-09-01', '2026-12-14', '2026-11-02'):
                with self.assertRaises(ValueError):
                    backfill.development_source(root, day)

    def test_historical_gate_runs_before_any_source_access(self):
        import gap_backfill as backfill
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(model, 'verify_gate', side_effect=ValueError('gate pending')) as gate:
                with self.assertRaisesRegex(ValueError, 'gate pending'):
                    backfill.historical(Path(folder), Path(folder)/'out', ['2026-01-05'])
                gate.assert_called_once()
                self.assertFalse((Path(folder)/'out').exists())


if __name__ == '__main__':
    unittest.main()
