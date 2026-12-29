from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def environment():
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(root, *args):
    return subprocess.check_output(
        ["git", *args], cwd=root, env=environment(), text=True, stderr=subprocess.PIPE
    )


@contextmanager
def checkout(repo, revision="HEAD"):
    with TemporaryDirectory(prefix="harness_", dir="/tmp") as base:
        tree = Path(base) / "attempt"
        git(repo, "worktree", "add", "-q", "--detach", tree, revision)
        try:
            yield tree
        finally:
            git(repo, "worktree", "remove", "--force", tree)
