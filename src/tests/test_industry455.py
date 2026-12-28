import unittest,json
from gap_committee import review
class Industry(unittest.TestCase):
    def test_filter(self):
        def call(role,task,context):
            for leak in ('mercatus','fedprimerate','costco','Kroger','Preview','37%'):
                self.assertNotIn(leak,context)
            s=json.loads(context)['sources']
            self.assertIn('0.4',s['Spending']['text'])
            self.assertIn('Growth',s)
            self.assertNotIn('quote',s['Inflation'])
            return dict(source='Spending',quote=s['Spending']['text'],analysis='Can switching be established?')
        result=review(call,industry=True)
        self.assertEqual(len(result['notes']),6)
        self.assertEqual(result['status'],'WITHHELD')
    def test_no_preview(self):
        with self.assertRaises(ValueError): review(None,industry=True,enriched=True)
