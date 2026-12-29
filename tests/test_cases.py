from unittest import TestCase
from code_harness.editor import anchor


class Seeds(TestCase):
    def test_boundaries(self):
        from code_harness.eval_suite.batch1 import CASES
        self.check_cases(CASES)

    def check_cases(self, cases):
        for slug, issue, files, edits in cases:
            for path, old, new in (edit.values() for edit in edits):
                compile(anchor(files[path], old, new, path), path, "exec")

    def test_migrations(self):
        from code_harness.eval_suite.batch2 import CASES
        self.check_cases(CASES)
