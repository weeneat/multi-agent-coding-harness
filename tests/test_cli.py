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
