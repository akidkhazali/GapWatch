import unittest, json
from unittest.mock import Mock
import gap_senior461q as q

class Qualification(unittest.TestCase):
    def setUp(self):
        self.note: dict = dict(driver='Repeat orders', rival='Orders pulled forward', cash='Unknown', expectations='Unavailable', reaction='Unknown', question='Do renewals rise?', metric='Renewal rate', comparison='Next quarter versus prior year', favors_driver='Higher', favors_rival='Lower')
        for key in ('growth','sustainability','profitability','value_creation'):
            self.note[key] = dict(status='UNRESOLVED', basis='Orders alone insufficient', missing='Comparable results', sources=['EA'])

    def check_note(self):
        send = Mock(return_value=dict(model=q.MODEL, choices=[dict(finish_reason='stop', message=dict(content=json.dumps(self.note)))]))
        audit = q.review(send, {'EA':'Orders reported'}, 'release close')
        send.assert_called_once()
        self.assertEqual(audit['verdict'],'WITHHELD')
        return audit

    def test_valid(self):
        self.assertEqual(self.check_note()['brief'], self.note)

    def test_invalid(self):
        for key,value in [('growth',None),('metric',' '),('favors_driver','Lower'),('question','Profit 90%'),('verdict','BUY')]:
            self.setUp()
            self.note[key]=value
            self.assertNotIn('brief',self.check_note())

    def test_evidence(self):
        for key,value in [('sources',['EX']),('status','PASS'),('missing','')]:
            self.setUp()
            self.note['value_creation'][key]=value
            self.assertNotIn('brief',self.check_note())
