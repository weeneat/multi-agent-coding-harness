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
