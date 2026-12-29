import json
import subprocess
import sys

from .test_tree import Repo


class CLI(Repo):
    def test_demo(self):
        request = self.repo / "input.json"
        argv = [sys.executable, "-m", "code_harness", self.repo, request,
                sys.executable, "-c", "import a; assert a.x == 1"]
        for old in ("x = 0", "missing"):
            request.write_text(json.dumps(dict(path="a.py", old=old, new="x = 1")))
            result = subprocess.run(argv, capture_output=True, text=True, timeout=10)
            if old == "missing":
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("match", result.stderr)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("+x = 1", result.stdout)

    def test_roles(self):
        request = self.repo / "input.json"
        edit = dict(path="a.py", old="x = 0", new="x = 1")
        spec = dict(issue="set x", plan={"a.py": 0}, replies=[[], [edit]])
        request.write_text(json.dumps(spec))
        result = subprocess.run(
            [sys.executable, "-m", "code_harness", self.repo, request,
             sys.executable, "-c", "import a; assert a.x == 1"],
            capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("+x = 1", result.stdout)
        self.assertIn("nonempty", result.stderr)

    def test_parallel(self):
        request = self.repo / "input.json"
        scripts = [dict(plan={"a.py": 0}, replies=[[dict(path="a.py", old="x = 0", new=line)]])
                   for line in ("print(1)", "x = 1")]
        request.write_text(json.dumps(dict(issue="fix", scripts=scripts, rounds=1)))
        result = subprocess.run([sys.executable, "-m", "code_harness", self.repo, request, "true"],
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(json.loads(result.stderr)["winner"], 1)
        self.assertIn("+x = 1", result.stdout)
        self.assertNotIn("print(1)", result.stdout)
