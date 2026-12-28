import unittest
from wmt_b4 import gap
class Replay(unittest.TestCase):
 def test_bounds(self):
  for m,v in [(-2,-3),(0,-1),(1,0),(2,0),(3,0),(4,1)]: self.assertEqual(gap(m,1,3),v)
  self.assertEqual(gap(2,-3,-1),3)
