import unittest
from gap_research_tools import Session

class Analyst(unittest.TestCase):
    def test_read_and_stop(self):
        from gap_analyst import investigate
        s=Session(lambda op,_: {'results':[{'url':'https://example.org'}]} if op=='search' else {'content':'preview'})
        actions=iter([{'search':'WMT estimates'},{'read':0},{'finish':'missing annual'}])
        result=investigate(s,lambda _:next(actions))
        self.assertEqual(result['documents'][0],'preview')
        self.assertEqual(result['stop'],'missing annual')

    def test_duplicate(self):
        from gap_analyst import investigate
        s=Session(lambda *_: {'results':[]})
        investigate(s,lambda _: {'search':'WMT estimates'})
        self.assertEqual(s.remaining,5)

    def test_budget(self):
        from gap_analyst import investigate
        s=Session(lambda *_: {'results':[]})
        result=investigate(s,lambda state: {'search':'WMT estimates '+str(s.remaining)})
        self.assertEqual((s.remaining,result['stop']),(0,'budget'))
