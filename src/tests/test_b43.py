import unittest
from gap_expectations import assess, preview
class Expectations(unittest.TestCase):
 def test_late(self):
  for d in ['2024-11-18T21:00:01Z','2024-11-19','']:
   with self.assertRaises(ValueError): assess(dict(preview(),at=d))
 def test_basis(self):
  for k in ['period','metric','issuer','kind']:
   with self.assertRaises(ValueError): assess(dict(preview(),**{k:'wrong'}))
 def test_quarter(self):
  r=assess(preview());self.assertEqual(r['difference_m'],1868);self.assertIsNone(r['annual_consensus'])
