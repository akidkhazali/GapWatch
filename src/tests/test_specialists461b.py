import unittest
from threading import Barrier
from gap_specialists461b import review, snapshot

class Specialists(unittest.TestCase):
    def test_parallel_and_fail_closed(self):
        barrier = Barrier(3)
        calls = []
        def fake(role, prompt, context, usage):
            calls.append(context)
            barrier.wait(timeout=3)
            return dict(quote='invented', bull='review', bear='review', test='measure')
        report = review(dict(Growth='facts'),fake)
        self.assertEqual(len(calls),3)
        self.assertEqual(len(set(calls)),1)
        self.assertEqual(report['gate'],'blocked')
        self.assertEqual(len(report['errors']),3)
        self.assertEqual(len(report['responses']),3)

    def test_tamper(self):
        with self.assertRaises(ValueError):
            snapshot(b'{}')
