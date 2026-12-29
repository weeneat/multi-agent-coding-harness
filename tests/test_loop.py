import sys

from code_harness.orchestrator import attempt
from code_harness.sandbox import git
from .test_tree import Repo


class Loop(Repo):
    def test_retry(self):
        def model(q):
            if q["role"] == "planner":
                return {"a.py": 0}
            value = 2 if q["feedback"] else 1
            return [dict(path="a.py", old="x = 0", new=f"x = {value}")]

        command = [sys.executable, "-c", "import a; assert a.x == 2"]
        head = git(self.repo, "rev-parse", "HEAD").strip()
        result = attempt(self.repo, head, "set x", command, model)
        self.assertIn("+x = 2", result["patch"])
        self.assertEqual(result["iterations"], 2)
        self.assertIn("AssertionError", result["failures"][0]["message"])

    def test_cycle(self):
        from code_harness.orchestrator import signature

        self.assertEqual(signature({"file": "/tmp/harness_x/attempt/a.py"}),
                         signature({"file": "/tmp/harness_y/attempt/a.py"}))
        self.assertNotEqual(signature("assert 1"), signature("assert 2"))

        def model(q):
            if q["role"] == "planner":
                return {"a.py": 0}
            value = 2 if "hint" in q["feedback"] else 1
            return [dict(path="a.py", old="x = 0", new=f"x = {value}")]

        command = [sys.executable, "-c", "import a; assert a.x == 2"]
        head = git(self.repo, "rev-parse", "HEAD").strip()
        result = attempt(self.repo, head, "set x", command, model)
        self.assertEqual(result["cycles"], 1)
        self.assertIn("+x = 2", result["patch"])

    def test_parallel(self):
        from threading import Barrier
        from code_harness.orchestrator import compete, winner

        gate = Barrier(2)

        def model(q):
            if q["role"] == "planner":
                return {"a.py": 0}
            gate.wait(timeout=5)
            new = ["x = 1  # longer", "x = 1"][q["attempt"]]
            return [dict(path="a.py", old="x = 0", new=new)]

        results = compete(self.repo, "change", ["true"], lambda _: model)
        self.assertTrue(all(row["patch"] for row in results))
        self.assertEqual(winner(results)["attempt"], 1)
        self.assertIsNone(winner([{"patch": ""}]))
        self.assertIsNone(winner([]))
        self.assertEqual(git(self.repo, "worktree", "list").count(str(self.repo)), 1)

    def test_timeout(self):
        from subprocess import TimeoutExpired
        from code_harness.orchestrator import compete, winner

        def model(q):
            if not q["attempt"]:
                raise TimeoutExpired("model", 1)
            if q["role"] == "planner":
                return {"a.py": 0}
            return [dict(path="a.py", old="x = 0", new="x = 1")]

        results = compete(self.repo, "set x", ["true"], lambda _: model, rounds=1)
        self.assertEqual(winner(results)["attempt"], 1)
