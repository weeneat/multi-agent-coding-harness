import subprocess
import sys
from unittest import TestCase

from code_harness.agents import provider


class Provider(TestCase):
    def test_command(self):
        py = [sys.executable, "-c"]
        script = "import json, sys; print(json.dumps(json.load(sys.stdin)['role']))"
        self.assertEqual(provider(py + [script])({"role": "planner"}), "planner")
        with self.assertRaises(ValueError):
            provider(py + ["print('bad')"])({})
        with self.assertRaises(subprocess.TimeoutExpired):
            provider(["sleep", "3"], timeout=0.05)({})

    def test_roles(self):
        from code_harness.agents import code, plan_files
        from pathlib import Path

        stats = {"bytes": 0}
        root = Path.cwd()
        path = "code_harness/__main__.py"
        context = plan_files(lambda q: {path: 0}, stats, root, "fix", 0)
        self.assertIn("def main", context[path])
        self.assertEqual(code(lambda q: [q["role"]], stats, "fix", 0, context, {}), ["coder"])
        self.assertGreater(stats["bytes"], len(context[path]))
        with self.assertRaises(ValueError):
            plan_files(lambda q: [], stats, root, "fix", 0)
