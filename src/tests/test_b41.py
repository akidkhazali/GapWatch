import unittest
from wmt_b41 import run
class Review(unittest.TestCase):
 def test_model(self):
  w,grid=run();self.assertTrue(.06<w<.08);self.assertEqual(len(grid),81)
  self.assertTrue(all(x[-1]==0 for x in run(0)[1]))
  with self.assertRaises(ValueError):run(g=.1)
