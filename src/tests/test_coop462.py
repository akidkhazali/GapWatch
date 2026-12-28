import unittest,json
import gap_coop462 as a
class Coop(unittest.TestCase):
    def test_control(self):
        body=a.prepare()
        packet=json.loads(body['messages'][1]['content'])
        self.assertEqual(set(packet.pop('unverified_drafts')),set(a.s.ROLES))
        self.assertEqual(packet,json.loads(a.control()['request']['messages'][1]['content']))
    def test_reject(self):
        self.assertEqual(a.evaluate({'model':a.s.MODEL,'choices':[dict(finish_reason='stop',message={'content':'{}'})]})['reason'],'Schema')
    def test_wrong_model(self):
        self.assertNotIn('brief',a.evaluate({'model':'other'}))
