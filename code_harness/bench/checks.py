import sys
from time import perf_counter

from ..sandbox import checkout, git
from ..sandbox.runner import run

TEST = ["env", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1", "PYTEST_ADDOPTS=",
        sys.executable, "-B", "-m", "pytest", "-q", "--showlocals", "--color=no"]


def reference(repo, edits):
    start = perf_counter()
    with checkout(repo) as tree:
        entered = perf_counter()
        code, log = run(tree, TEST)
        if code != 1 or "1 failed" not in log:
            raise RuntimeError(f"bad red control: {log}")
        leaving = perf_counter()
    overhead = (entered - start + (perf_counter() - leaving)) * 1000
    with checkout(repo) as tree:
        for edit in edits:
            source = tree / edit["path"]
            text = source.read_text()
            if text.count(edit["old"]) != 1:
                raise RuntimeError("bad reference anchor")
            source.write_text(text.replace(edit["old"], edit["new"]))
        code, log = run(tree, TEST)
        if code or "1 passed" not in log:
            raise RuntimeError(f"bad green control: {log}")
        return git(tree, "diff", "--no-color", "HEAD"), overhead


def validate(rows, expected, multi, full):
    from ..orchestrator import winner

    if len(rows) != 3 or not expected or not winner(rows):
        raise RuntimeError("incomplete or unsolved task")
    for i, row in enumerate(rows):
        passed = full or not multi or i == 2
        failures = (2 - i if full else int(i < 2)) if multi else 0
        if (row["patch"] != (expected if passed else "")
                or len(row["failures"]) != failures
                or any(f.get("status") != 1 for f in row["failures"])
                or row["cycles"] != int(failures == 2)):
            raise RuntimeError(f"unexpected result for attempt {i}: {row}")


def evaluate(case, reverse=False):
    from . import replay
    from ..eval_suite import seed
    from ..orchestrator import compete

    slug, issue, files, edits = case
    with seed(files) as repo:
        expected, ms = reference(repo, edits)
        task = dict(name=slug, worktree_ms=ms)
        for full in (reverse, not reverse):
            start = perf_counter()
            rows = compete(repo, issue, TEST, lambda _: replay(edits), 3,
                           3 if full else 1, sources=None if full else files)
            seconds = perf_counter() - start
            validate(rows, expected, len(edits) > 1, full)
            task["full" if full else "single"] = dict(seconds=seconds, rows=rows)
    return task
