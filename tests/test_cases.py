from unittest import TestCase
from code_harness.editor import anchor


class Seeds(TestCase):
    def test_boundaries(self):
        from code_harness.eval_suite.batch1 import CASES
        self.check_cases(CASES)

    def check_cases(self, cases):
        for slug, issue, files, edits in cases:
            self.assertGreaterEqual(len(files), 3, slug)
            for edit in edits:
                compile(anchor(files[edit["path"]], **edit), edit["path"], "exec")

    def test_migrations(self):
        from code_harness.eval_suite.batch2 import CASES
        self.check_cases(CASES)

    def test_concurrency(self):
        from code_harness.eval_suite.batch3 import CASES
        self.check_cases(CASES)

    def test_formats(self):
        from code_harness.eval_suite.batch4 import CASES
        self.check_cases(CASES)

    def test_state(self):
        from code_harness.eval_suite.batch5 import CASES
        self.check_cases(CASES)
