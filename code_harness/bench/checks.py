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
