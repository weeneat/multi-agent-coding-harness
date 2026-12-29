from pathlib import Path

from ..sandbox import checkout, git
from ..sandbox.runner import run


def source(root, path):
    target = root / path
    if (not path.endswith(".py") or Path(path).is_absolute()
            or target.resolve() != target or not target.is_file()
            or path not in git(root, "ls-files", "-z").split("\0")):
        raise ValueError(f"expected tracked regular Python path: {path}")
    return target


def replace(root, path, old, new):
    target = source(root, path)
    text = target.read_text()
    if not old or text.count(old) != 1:
        raise ValueError(f"{path}: expected one match for {old!r}")
    updated = text.replace(old, new)
    compile(updated, path, "exec")
    target.write_text(updated)


def repair(repo, edit, command):
    with checkout(repo) as tree:
        replace(tree, **edit)
        code, log = run(tree, command)
        return code, log if code else git(tree, "diff", "HEAD")
