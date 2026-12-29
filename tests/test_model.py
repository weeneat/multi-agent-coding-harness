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
