from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from code_harness.sandbox import checkout, git
class Repo(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        git(self.repo, "init", "-q")
        (self.repo / "a.py").write_text("x = 0\n")
        git(self.repo, "add", ".")
        git(self.repo, "-c", "user.name=test", "-c", "user.email=test@example.org",
            "commit", "--no-gpg-sign", "-qm", "seed")
class Isolation(Repo):
    def test_failure(self):
        (self.repo / "a.py").write_text("dirty")
        with self.assertRaises(ValueError), checkout(self.repo) as tree:
            self.assertEqual((tree / "a.py").read_text(), "x = 0\n")
            (tree / "a.py").unlink()
            raise ValueError()
        self.assertFalse(tree.exists())
        self.assertEqual((self.repo / "a.py").read_text(), "dirty")
        self.assertNotIn(str(tree), git(self.repo, "worktree", "list"))
