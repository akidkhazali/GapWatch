import unittest
from gap_alternatives461d import generate

class Alternatives(unittest.TestCase):
    def test_pair(self):
        a = dict(driver='Availability', mechanism='Fewer stockouts prevent lost trips', assumption='Stockouts fell', missing='SKU stock rates', prediction='Gains concentrated in restocked stores')
        b = dict(driver='Access', mechanism='Shorter waits attract trips', assumption='Waits fell', missing='Queue times', prediction='Gains concentrate where queues shortened')
        for second,quote,gate in [(b,'Growth','manual review'),(a,'Growth','blocked'),(b,'wrong','blocked'),(b | dict(missing=' '),'Growth','blocked')]:
            note=dict(quote=quote,first=a,second=second,comparison='Match stores by prior traffic')
            report=generate({'Growth':'Growth'},lambda *args:note)
            self.assertEqual(report['gate'],gate)
            self.assertEqual(report['response'],note)
            self.assertEqual(report['status'],'WITHHELD')
