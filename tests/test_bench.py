from unittest import TestCase

from code_harness.eval_suite import CASES, seed


class Bench(TestCase):
    def test_seed(self):
        self.assertEqual(len({case[0] for case in CASES}), 15)
        files = CASES[0][2]
        with seed(files) as repo:
            self.assertEqual((repo / "pager.py").read_text(), files["pager.py"])
        with self.assertRaisesRegex(RuntimeError, "host"):
            with seed(files) as repo:
                (repo / "unexpected").touch()

    def test_script(self):
        from code_harness.bench import replay
        from code_harness.orchestrator import compete

        _, issue, files, edits = CASES[0]
        model = replay(edits)
        q = dict(role="coder", attempt=0, sources=files, feedback={})
        self.assertEqual(model(q), edits[:1])
        q["feedback"]["hint"] = "change"
        self.assertEqual(model(q), edits)
        with seed(files) as repo:
            def coder(request):
                self.assertEqual(request["role"], "coder")
                return model(request)

            rows = compete(repo, issue, ["true"], lambda _: coder, 1, 1, sources=files)
        self.assertIn("bounds.py", rows[0]["patch"])

    def test_oracle(self):
        from code_harness.bench.checks import reference

        _, _, files, edits = CASES[0]
        with seed(files) as repo:
            patch, ms = reference(repo, edits)
        self.assertIn("+(page - 1)", patch.replace("    return ", ""))
        self.assertIn("pager.py", patch)
        self.assertGreater(ms, 0)

    def test_validation(self):
        from code_harness.bench.checks import validate

        row = dict(patch="good", attempt=0, failures=[], cycles=0)
        validate([row] * 3, "good", False, True)
        for rows in ([row], [row, row, dict(row, patch="wrong")]):
            with self.assertRaises(RuntimeError):
                validate(rows, "good", False, True)

    def test_metrics(self):
        from code_harness.bench import metrics

        row = dict(patch="ok", attempt=1, iterations=2, cycles=0, bytes=40)
        rows = [dict(row, patch="", iterations=1), row, row]
        report = metrics([dict(full=dict(rows=rows, seconds=1))], "full")
        self.assertEqual(report["pass1"], 0)
        self.assertEqual(report["pass3"], 1)
        self.assertEqual(report["estimated_tokens_per_solve"], 30)
        self.assertEqual(report["mean_winner_iterations"], 2)
        self.assertEqual(report["test_rounds"], 5)

    def test_unknown(self):
        from code_harness.bench.__main__ import main
        with self.assertRaises(SystemExit):
            main(["no-such-bug"])

    def test_limit(self):
        import json
        from contextlib import redirect_stdout
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from code_harness.bench import __main__ as cli

        row = dict(patch="ok", attempt=1, iterations=1, cycles=0, bytes=40)
        mode = dict(rows=[row] * 3, seconds=1)
        fake = dict(single=mode, full=mode, worktree_ms=150)
        with TemporaryDirectory() as folder, redirect_stdout(None):
            with patch.object(cli, "evaluate", return_value=fake):
                self.assertEqual(cli.main(["pages"], Path(folder)), 1)
            report, = Path(folder).glob("subset-*.json")
            self.assertFalse(json.loads(report.read_text())["passed"])
