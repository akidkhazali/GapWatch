"""Entirely synthetic provider-to-formal integration; no network."""
import json
import tempfile
from typing import Any
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import date, timedelta
import gap_backfill as b
import gap_model_a as m

class FullPreparation(unittest.TestCase):
    def test_full_synthetic_provider_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); out=root/'out'
            days=m.sessions('2026-01-05','2026-10-30')
            review=root/'review.txt'; review.write_text('SYNTHETIC ONLY')
            ref=dict(path=review.name,sha256=b.digest(review))
            evidence: dict[str, Any]=dict(schema='gapwatch-historical-evidence-v1',weeks={},historical_membership_review=ref,ticker_mapping_review=ref)
            for day in days:
                week=str(date.fromisoformat(day)-timedelta(days=date.fromisoformat(day).weekday()))
                history=m.sessions(str(date.fromisoformat(week)-timedelta(days=50)),str(date.fromisoformat(week)-timedelta(days=1)))[-20:]
                ranking={f'S{i:03}':float(200-i) for i in range(100)}
                roster=dict(week=week,ranking_sessions=history,ranking=ranking)
                evidence['weeks'][week]=dict(roster=roster,evidence=dict(kind='point-in-time-source-evidence',source_reference='SYNTHETIC',effective_from=week,effective_to=str(date.fromisoformat(week)+timedelta(days=6)),members=list(ranking),ticker_mapping={s:'ALIAS'+s for s in ranking},totals={d:ranking for d in history}))
            ep=root/'evidence.json'; ep.write_text(json.dumps(evidence))
            aliases=[]
            def provider(endpoint,params):
                self.assertTrue((out/'.writer.lock').exists())
                with self.assertRaises(FileExistsError):
                    with b.writer_lock(out):
                        pass
                symbols=params['symbols'].split(','); aliases.extend(symbols)
                if endpoint=='bars':
                    yield {'bars':{s:[dict(t=params['start'],c=100.,v=10.,vw=100.)] for s in symbols},'next_page_token':None}
                else:
                    stamp=m.pd.Timestamp(params['end'])-m.pd.Timedelta(seconds=1)
                    yield {'quotes':{s:[dict(t=stamp.isoformat(),bp=99.,ap=101.,bs=10,**{'as':10})] for s in symbols},'next_page_token':None}
            with patch.object(m,'verify_gate',return_value=dict(expected=500,joined=500)),patch('export_archive.request',side_effect=provider):
                for offset in range(0,len(days),20):
                    b.historical(root,out,days[offset:offset+20],evidence_path=ep,batch_size=20)
                manifest=m.read_json(out/'manifest.json')
                self.assertEqual(len(manifest['days']),208)
                self.assertTrue(all(s=='SPY' or s.startswith('ALIAS') for s in aliases))
                for day,item in manifest['days'].items():
                    self.assertEqual(Path(item['path']).parts[0], 'protected-final' if day>='2026-09-01' else 'development-fit')
                original=m.read_json
                def guarded(path):
                    if 'protected-final' in Path(path).parts:
                        self.assertTrue((out/'model-a-final-opened.json').exists())
                    return original(path)
                with patch.object(m,'read_json',side_effect=guarded):
                    result=m.formal(out,out/'manifest.json',out/'result.json',True)
                self.assertEqual(result['evaluation']['gross_rows'],4300)
                evidence['extra']='changed'; ep.write_text(json.dumps(evidence))
                with self.assertRaisesRegex(ValueError,'evidence changed'):
                    b.historical(root,out,[days[0]],evidence_path=ep)
            self.assertFalse((out/'.writer.lock').exists())

    def test_reviews_mandatory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); ep=root/'e.json'
            ep.write_text(json.dumps(dict(schema='gapwatch-historical-evidence-v1',weeks={})))
            with patch.object(m,'verify_gate',return_value=dict(expected=500,joined=500)):
                with self.assertRaisesRegex(ValueError,'review'):
                    b.historical(root,root/'out',['2026-01-05'],evidence_path=ep)
