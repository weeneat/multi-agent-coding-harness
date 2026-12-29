import sys
from unittest import TestCase

from code_harness.sandbox.runner import run


class Limits(TestCase):
    def test_caps(self):
        py = [sys.executable, "-c"]
        check = "import resource as r; print(r.getrlimit(r.RLIMIT_CPU), r.getrlimit(r.RLIMIT_AS))"
        self.assertEqual(run(".", py + [check], cpu=2, memory=64),
                         (0, "(2, 2) (67108864, 67108864)\n"))
        self.assertIn("MemoryError", run(".", py + ["bytearray(2**27)"], memory=64)[1])
        self.assertEqual(run(".", ["sleep", "3"], timeout=0.08)[0], 124)
