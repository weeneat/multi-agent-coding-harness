from unittest import TestCase

from code_harness.agents.feedback import summarize


class Feedback(TestCase):
    def test_formats(self):
        log = "header\n> assert n == 1\nE   assert 2 == 1\nn = 2\nt.py:4: AssertionError\n1 failed"
        data = summarize(log)
        self.assertEqual((data["file"], data["line"]), ("t.py", 4))
        self.assertIn("n = 2", data["message"])
        self.assertIn("assert 2", data["message"])
        self.assertNotIn("failed", data["message"])
        self.assertEqual(summarize("a.c:3:5: error: name"),
                         dict(file="a.c", line=3, message="5: error: name"))
        self.assertEqual(summarize('  File "x.py", line 9\nTypeError: bad')["line"], 9)
        self.assertEqual(len(summarize("x" * 2000)["message"]), 1600)
