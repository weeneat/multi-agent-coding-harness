from code_harness.agents.verify import guard, protected
from .test_tree import Repo


class Guard(Repo):
    def test_policy(self):
        for path in ("x/Tests/helper.py", "test_x.py", "foo_test.py", "conftest.py"):
            self.assertTrue(protected(path))
        edit = dict(path="a.py", old="x = 0", new="print (1)")
        with self.assertRaisesRegex(ValueError, "unplanned"):
            guard(self.repo, {}, [edit])
        with self.assertRaisesRegex(ValueError, "debug"):
            guard(self.repo, {"a.py": 0}, [edit])

    def test_mutation(self):
        import sys
        from code_harness.editor import repair
        from code_harness.sandbox import git

        test = self.repo / "test_a.py"
        test.write_text("assert True")
        git(self.repo, "add", ".")
        git(self.repo, "-c", "user.name=test", "-c", "user.email=test@example.org",
            "commit", "--no-gpg-sign", "-qm", "test")
        change = dict(path="a.py", old="x = 0", new="x = 1")
        with self.assertRaisesRegex(ValueError, "changed tracked"):
            repair(self.repo, change, [sys.executable, "-c", "import os; os.unlink('test_a.py')"])
        self.assertTrue(test.exists())

    def test_swap(self):
        (self.repo / "a.py").write_text("print('ok')\n")
        edit = dict(path="a.py", old="print('ok')", new="breakpoint()")
        with self.assertRaisesRegex(ValueError, "debug"):
            guard(self.repo, {"a.py": 0}, [edit])
        self.assertTrue(protected("testLogic.py"))
