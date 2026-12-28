import unittest
from gap_committee import review, validate, packet
class Committee(unittest.TestCase):
 def test_future(self):
  with self.assertRaises(ValueError): packet('2024-08-01T00:00:00Z')
 def test_fake_quote(self):
  with self.assertRaises(ValueError): validate(dict(source='Q3',quote='unsupported claim',analysis='x'))
 def test_failure(self):
  def offline(*args): raise TimeoutError
  result=review(offline)
  self.assertEqual(result['status'],'WITHHELD')
  self.assertEqual(len(result['errors']),3)
