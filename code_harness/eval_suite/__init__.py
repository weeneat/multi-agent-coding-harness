from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sandbox import git
from . import batch1, batch2, batch3, batch4, batch5

CASES = batch1.CASES + batch2.CASES + batch3.CASES + batch4.CASES + batch5.CASES


@contextmanager
def seed(files):
    with TemporaryDirectory(dir="/tmp") as directory:
        repo = Path(directory)
        git(repo, "init", "-q")
        for path, text in files.items():
            (repo / path).write_text(text)
        git(repo, "add", "-f", ".")
        git(repo, "-c", "user.name=bench", "-c", "user.email=bench@example.org",
            "commit", "--no-gpg-sign", "-qm", "seed")

        def state():
            return (git(repo, "worktree", "list", "--porcelain"),
                    git(repo, "status", "--porcelain", "--ignored"),
                    [(repo / p).read_bytes() for p in files])

        baseline = state()
        yield repo
        if state() != baseline:
            raise RuntimeError("host or worktree list changed")
