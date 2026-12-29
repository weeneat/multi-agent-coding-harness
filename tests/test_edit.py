import sys

from code_harness.editor import repair, source
from .test_tree import Repo


class Edit(Repo):
    def test_repair(self):
        command = [sys.executable, "-c", "import a; assert a.x == 2"]
        change = dict(path="a.py", old="x = 0", new="x = 1")
        self.assertNotEqual(repair(self.repo, change, command)[0], 0)
        change["new"] = "x = 2"
        self.assertIn("+x = 2", repair(self.repo, change, command)[1])

    def test_path(self):
        for path in ("../a.py", "/tmp/a.py", ".git/config"):
            with self.assertRaises(ValueError):
                source(self.repo, path)

    def test_anchor(self):
        from code_harness.editor import anchor

        self.assertEqual(anchor("#\na  \nb\n", "a\nb", "c", "p"), "#\nc\n")
        for text in ("a\na  \n", "  a", "alpha"):
            with self.assertRaisesRegex(ValueError, "p: expected one match"):
                anchor(text, "a", "b", "p")
