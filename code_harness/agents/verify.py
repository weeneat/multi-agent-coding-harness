from collections import Counter
import ast
import subprocess
from pathlib import Path

from ..editor import apply, source


def protected(path):
    file = Path(path.lower())
    return (any(part in {"tests", "test"} for part in file.parts)
            or file.name in {"conftest.py", "tests.py", "test.py"}
            or file.name.startswith("test") or file.name.endswith("_test.py"))


def debug_calls(file):
    nodes = ast.walk(ast.parse(file.read_bytes()))
    debug = {"print", "builtins.print", "breakpoint", "pdb.set_trace"}
    return Counter(ast.dump(n) for n in nodes
                   if isinstance(n, ast.Call) and ast.unparse(n.func) in debug)


def guard(tree, plan, edits):
    before = {}
    for edit in edits:
        path = edit.get("path") if isinstance(edit, dict) else None
        if not isinstance(path, str) or path not in plan or protected(path):
            raise ValueError(f"protected or unplanned path: {path}")
        file = source(tree, path)
        before[file] = debug_calls(file)
    apply(tree, edits)
    for file, count in before.items():
        if debug_calls(file) - count:
            raise ValueError(f"debug call added in {file.name}")


def verify(tree, revision, plan, edits, command, timeout=30):
    from ..sandbox import git
    from ..sandbox.runner import run

    guard(tree, plan, edits)
    args = ("diff", "--no-ext-diff", "--no-textconv", "--no-color", revision, "--")
    patch = git(tree, *args)
    if not patch:
        raise ValueError("empty diff")
    try:
        git(tree, "diff", "--check", revision, "--")
    except subprocess.CalledProcessError as error:
        raise ValueError(error.output.decode(errors="replace") or "diff check failed") from error
    code, log = run(tree, command, timeout)
    if git(tree, "rev-parse", "HEAD").strip() != revision or git(tree, *args) != patch:
        raise ValueError("test command changed tracked files or HEAD")
    return code, log if code else patch
