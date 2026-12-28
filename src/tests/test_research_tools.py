import unittest

class Tools(unittest.TestCase):
    def test_unknown_link(self):
        from gap_research_tools import Session
        with self.assertRaises(ValueError): Session(None).document('https://example.org')

    def test_limit(self):
        from gap_research_tools import Session
        s=Session(lambda *args: {'results':[]})
        for _ in range(6): self.assertEqual(s.search('WMT'), [])
        with self.assertRaises(RuntimeError): s.search('WMT')
