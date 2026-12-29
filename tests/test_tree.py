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

    def test_staged(self):
        from unittest.mock import patch

        def changes():
            return git(self.repo, "diff", "--cached"), git(self.repo, "diff")

        target = self.repo / "a.py"
        target.write_text("x = 5\n")
        git(self.repo, "add", "a.py")
        target.write_text("x = 6\n")
        before = changes()
        with patch.dict("os.environ", GIT_INDEX_FILE=str(self.repo / "index")):
            with checkout(self.repo) as tree:
                self.assertEqual((tree / "a.py").read_text(), "x = 0\n")
                self.assertEqual(git(tree, "status", "--porcelain"), "")
        self.assertEqual(before, changes())
        self.assertFalse((self.repo / "index").exists())
