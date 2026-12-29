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

    def test_batch(self):
        from code_harness.editor import apply
        from code_harness.sandbox import git

        (self.repo / "b.py").write_text("b = 1")
        (self.repo / "link.py").symlink_to("a.py")
        git(self.repo, "add", ".")
        first = dict(path="a.py", old="x = 0", new="x = 1")
        second = dict(path="b.py", old="b = 1", new="b =")
        with self.assertRaises(SyntaxError):
            apply(self.repo, [first, second])
        self.assertEqual((self.repo / "a.py").read_text(), "x = 0\n")
        with self.assertRaises(ValueError):
            apply(self.repo, [dict(first, path="link.py")])
        apply(self.repo, [first, dict(second, new="b = 2")])
        self.assertEqual((self.repo / "b.py").read_text(), "b = 2")

    def test_unified(self):
        from code_harness.editor import apply
        from code_harness.editor.unified import parse

        patch = "--- a/a.py\n+++ b/a.py\n@@ -8 +8 @@\n-x = 0\n+x = 2\n"
        apply(self.repo, parse(patch))
        self.assertEqual((self.repo / "a.py").read_text(), "x = 2\n")
        for bad in (patch.replace("-8", "-8,2"), patch.replace("b/a", "b/b"),
                    patch.replace("+x", "x")):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_blank(self):
        from code_harness.editor import apply
        from code_harness.editor.unified import parse

        apply(self.repo, parse("--- a/a.py\n+++ b/a.py\n@@ -1 +1,2 @@\n-x = 0\n+x = 1\n+\n"))
        self.assertEqual((self.repo / "a.py").read_bytes(), b"x = 1\n\n")

    def test_crlf(self):
        from code_harness.sandbox import git

        file = self.repo / "a.py"
        file.write_bytes(b"x = 0\r\ny = 1\r\n")
        self.assertIn("x = 0\r\n", git(self.repo, "diff"))

    def test_round_trip(self):
        from code_harness.editor import apply
        from code_harness.editor.unified import parse
        from code_harness.sandbox import checkout, git

        change = dict(path="a.py", old="x = 0", new="x = 1")
        patch = repair(self.repo, change, ["true"])[1]
        with checkout(self.repo) as tree:
            apply(tree, parse(patch))
            self.assertEqual(git(tree, "diff"), patch)
        with self.assertRaises(ValueError):
            parse(patch.replace("diff --git a/a.py", "diff --git a/b.py"))
