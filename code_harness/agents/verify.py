import ast
from pathlib import Path

from ..editor import apply, source


def protected(path):
    file = Path(path.lower())
    return (any(part in {"tests", "test"} for part in file.parts)
            or file.name in {"conftest.py", "tests.py", "test.py"}
            or file.name.startswith("test_") or file.name.endswith("_test.py"))


def debug_calls(file):
    nodes = ast.walk(ast.parse(file.read_bytes()))
    return sum(isinstance(n, ast.Call) and
               ast.unparse(n.func) in {"print", "builtins.print", "breakpoint", "pdb.set_trace"}
               for n in nodes)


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
        if debug_calls(file) > count:
            raise ValueError(f"debug call added in {file.name}")
