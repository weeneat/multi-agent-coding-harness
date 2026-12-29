from unittest import TestCase

from code_harness.eval_suite import CASES, seed


class Bench(TestCase):
    def test_seed(self):
        self.assertEqual(len({case[0] for case in CASES}), 15)
        files = CASES[0][2]
        with seed(files) as repo:
            self.assertEqual((repo / "pager.py").read_text(), files["pager.py"])
        with self.assertRaisesRegex(RuntimeError, "host"):
            with seed(files) as repo:
                (repo / "unexpected").touch()
