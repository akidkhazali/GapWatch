import unittest, hashlib

class Vintage(unittest.TestCase):
    def test_hidden(self):
        from gap_analyst import model_view
        state=dict(history=[],candidates=[dict(url='https://example.org/LEAK',title='LEAK')],documents={0:'LEAK'})
        self.assertNotIn('LEAK',str(model_view(state)))

    def test_gate(self):
        from gap_vintage import screen
        text='archived preview'
        url='https://example.org/a'
        row=dict(url=url,date='2024-11-15T12:00:00Z',title='LEAK')
        state=dict(candidates=[row],documents={'0':text})
        entry=dict(published=row['date'],updated=row['date'],captured='2024-11-18T20:59:00Z',archive='fixture',sha256=hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(screen(state,{url:entry})[0]['0'],text)
        for change in [dict(updated='2024-11-19T01:00:00Z'),dict(captured='2024-11-18T16:00:00-05:00'),dict(published='2024-11-15'),dict(sha256='bad'),dict(updated=None)]:
            self.assertFalse(screen(state,{url:entry|change})[0])
        self.assertFalse(screen(state,{})[0])
