import json, unittest
from gap_committee import review

class Integration(unittest.TestCase):
    def test_revision(self):
        def call(role,task,context):
            sources=json.loads(context)['sources']
            self.assertNotIn('Preview',sources)
            self.assertIn('1.625',sources['Income']['text'])
            return dict(source='Limits',quote=sources['Limits']['text'],analysis='No consensus.')
        result=review(call,revision=True)
        self.assertEqual(len(result['notes']),6)
        self.assertEqual(result['status'],'WITHHELD')
