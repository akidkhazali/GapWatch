import json, unittest
from gap_committee import review

class Integration(unittest.TestCase):
    def test_handoff(self):
        def call(role,task,context):
            d=json.loads(context)
            s=d['sources']
            self.assertNotIn('Preview',s)
            for key,number in [('Growth','5.46'),('Margins','8.16'),('Cash','1.556'),('Balance','30421'),('Actual','169588')]:
                self.assertIn(number,s[key]['text'])
            if role=='auditor': self.assertEqual(len(d['prior_notes']),5)
            return dict(source='Cash',quote=s['Cash']['text'],analysis='What changed?')
        result=review(call,fundamental=True)
        self.assertEqual(len(result['notes']),6)
        self.assertEqual(result['status'],'WITHHELD')

    def test_reject_partial(self):
        def call(role,task,context):
            return dict(source='Cash',quote=json.loads(context)['sources']['Cash']['text'][:15],analysis='Test')
        self.assertEqual(len(review(call,fundamental=True)['errors']),3)
