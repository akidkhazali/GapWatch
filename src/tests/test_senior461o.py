import unittest
from unittest.mock import Mock
import gap_senior461o as s

class Senior(unittest.TestCase):
    def test_rejection_reason(self):
        reply=dict(model=s.MODEL,choices=[dict(finish_reason='stop',message={'content':'{}'})])
        self.assertEqual(s.review(lambda _:reply)['reason'],'Schema')

    def test_reference_digits(self):
        packet=s.core(s.TIME)
        note=dict(judgement='MIXED',driver='See (Q3_reviewed_markdown.drivers, table)',rival='switching',cash='See Q3_reviewed_markdown.statements',test='compare',growth_quote=packet['calculations']['Growth']['text'],cash_quote=packet['calculations']['Cash']['text'])
        def replay(_):
            return dict(model=s.MODEL,choices=[dict(finish_reason='stop',message={'content':s.json.dumps(note)})])
        self.assertEqual(s.review(replay).get('brief'),note)
        for text in ['Q3_reviewed_markdown.fake','Q3_reviewed_markdown.drivers 99%','Q3_reviewed_markdown.drivers2']:
            note['driver']=text
            self.assertEqual(s.review(replay)['reason'],'Unchecked number')

    def test_credentials(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            home=s.Path(folder)
            name='HERMES_CUSTOM_SERVERAS_CLICK_ABC12345_API_KEY'
            env={'HERMES_HOME':folder}
            config=f'model:\n  default: {s.MODEL}\n  base_url: https://serveras.click/v1\n  api_key: ${{{name}}}\n'
            (home/'config.yaml').write_text(config)
            (home/'.env').write_text(name+'=dummy-value')
            self.assertEqual(s.credential(env),'dummy-value')
            (home/'config.yaml').write_text(config.replace('serveras.click','wrong.invalid'))
            with self.assertRaises(ValueError): s.credential(env)
            env['GAPWATCH_SENIOR_KEY']='dedicated'
            self.assertEqual(s.credential(env),'dedicated')
            env['GAPWATCH_SENIOR_KEY']='${MISSING}'
            with self.assertRaises(ValueError): s.credential(env)

    def test_timeout(self):
        send=Mock(side_effect=TimeoutError)
        result=s.review(send)
        send.assert_called_once()
        self.assertEqual(result['error'],'TimeoutError')
        self.assertNotIn('brief',result)

    def test_invalid(self):
        for reply in ({'model':'other'},dict(model=s.MODEL,choices=[])):
            send=Mock(return_value=reply)
            result=s.review(send)
            self.assertIn('error',result)
            send.assert_called_once()

    def test_redirect(self):
        conn=Mock()
        conn.getresponse.return_value.status=307
        with unittest.mock.patch.object(s.http.client,'HTTPSConnection',return_value=conn):
            result=s.review(lambda b:s.post(b,'dummy'))
            self.assertIn('error',result)
        conn.request.assert_called_once()
        self.assertEqual(result['http_status'],307)

