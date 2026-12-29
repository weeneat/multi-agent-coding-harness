import re


def parse(patch):
    lines = iter(patch.splitlines())
    path, edits = None, []
    for line in lines:
        if line.startswith("diff --git "):
            metadata = line
            line = next(lines, "")
            if re.fullmatch(r"index [a-f0-9]+\.\.[a-f0-9]+(?: 100(?:644|755))?", line):
                line = next(lines, "")
            name = line.removeprefix("--- a/")
            if not line.startswith("--- a/") or metadata != f"diff --git a/{name} b/{name}":
                raise ValueError(f"inconsistent Git header near {metadata!r}")
        if line.startswith("--- a/"):
            path = line[6:]
            if next(lines, "") != "+++ b/" + path:
                raise ValueError(f"{path}: expected matching +++ b/ header")
            line = next(lines, "")
        header = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*", line)
        if not path or not header:
            raise ValueError(f"expected unified hunk near {line!r}")
        before, after = [], []
        left, right = int(header[2] or 1), int(header[4] or 1)
        while left or right:
            row = next(lines, "")
            if not row or row[0] not in "+- ":
                raise ValueError(f"{path}:{header[1]} malformed or short hunk at {row!r}")
            if row[0] != "+":
                before.append(row[1:])
                left -= 1
            if row[0] != "-":
                after.append(row[1:])
                right -= 1
            if min(left, right) < 0:
                raise ValueError(f"{path}:{header[1]} inconsistent hunk counts")
        edits.append(dict(path=path, old="".join(s + "\n" for s in before),
                          new="".join(s + "\n" for s in after)))
    return edits
