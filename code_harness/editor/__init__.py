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


def anchor(text, old, new, path):
    if not all(isinstance(s, str) for s in (old, new)) or not old.strip():
        raise ValueError(f"{path}: expected nonempty search and string replacement")
    lines = text.splitlines(keepends=True)
    stripped = [line.rstrip() for line in lines]
    needle = [line.rstrip() for line in old.splitlines()]
    width = len(needle)
    matches = [i for i in range(len(lines)) if stripped[i:i + width] == needle]
    if len(matches) != 1:
        numbers = [i + 1 for i in matches[:5]]
        raise ValueError(f"{path}: expected one match for {needle[0]!r}, lines {numbers}")
    start = matches[0]
    end = start + width
    if new and not new.endswith("\n") and lines[end - 1].endswith("\n"):
        new += "\n"
    return "".join(lines[:start] + [new] + lines[end:])


def replace(root, path, old, new):
    target = source(root, path)
    updated = anchor(target.read_text(), old, new, path)
    compile(updated, path, "exec")
    target.write_text(updated)


def repair(repo, edit, command):
    with checkout(repo) as tree:
        replace(tree, **edit)
        code, log = run(tree, command)
        return code, log if code else git(tree, "diff", "HEAD")
