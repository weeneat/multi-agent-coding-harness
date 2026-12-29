from pathlib import Path

from ..sandbox import checkout, git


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


def apply(root, edits):
    if not isinstance(edits, list) or not edits:
        raise ValueError("expected nonempty edit list")
    originals, pending = {}, {}
    for edit in edits:
        if not isinstance(edit, dict) or edit.keys() != {"path", "old", "new"}:
            raise ValueError("each edit requires path, old, new")
        path = edit["path"]
        if not isinstance(path, str):
            raise ValueError("expected a path string")
        target = source(root, path)
        if target not in pending:
            originals[target] = target.read_bytes()
            pending[target] = originals[target].decode()
        pending[target] = anchor(pending[target], edit["old"], edit["new"], path)
    for target, text in pending.items():
        compile(text, str(target), "exec")
    try:
        for target, text in pending.items():
            target.write_text(text)
    except OSError:
        for target, data in originals.items():
            target.write_bytes(data)
        raise


def repair(repo, edit, command):
    from ..agents.verify import verify
    with checkout(repo) as tree:
        revision = git(tree, "rev-parse", "HEAD").strip()
        return verify(tree, revision, {edit["path"]: 0}, [edit], command)
