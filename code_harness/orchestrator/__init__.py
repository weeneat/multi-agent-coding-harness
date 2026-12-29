import hashlib
import json
import re
from subprocess import TimeoutExpired

from ..agents import code, plan_files
from ..agents.feedback import summarize
from ..agents.verify import verify
from ..sandbox import checkout


def signature(feedback):
    text = json.dumps(feedback, sort_keys=True)
    stable = re.sub(r"/tmp/harness_[^/ ]+/attempt/|0x[0-9a-fA-F]+|\b[0-9.]+s\b", "#", text)
    return hashlib.sha256(stable.encode()).hexdigest()


def attempt(repo, revision, issue, command, model, number=0, rounds=3, timeout=30, sources=None):
    stats = dict(attempt=number, revision=revision, bytes=0, cycles=0, failures=[], patch="")
    previous = None
    feedback, context = {}, sources
    for iteration in range(1, rounds + 1):
        stats["iterations"] = iteration
        with checkout(repo, revision) as tree:
            try:
                if context is None:
                    context = plan_files(model, stats, tree, issue, number)
                edits = code(model, stats, issue, number, context, feedback)
                status, output = verify(tree, revision, context, edits, command, timeout)
                if status == 0:
                    stats["patch"] = output
                    return stats
                feedback = dict(status=status, **summarize(output))
            except TimeoutExpired:
                feedback = {"message": "model response timed out"}
            except (SyntaxError, ValueError) as error:
                feedback = {"message": str(error)[:1600]}
            current = signature(feedback)
            if current == previous:
                stats["cycles"] += 1
                feedback["hint"] = "Repeated failure. Reconsider the boundary or caller and change strategy."
            previous = current
            stats["failures"].append(feedback)
    return stats


def winner(results):
    passing = (row for row in results if row["patch"])
    return min(passing, key=lambda row: (len(row["patch"].encode()), row["attempt"]),
               default=None)


def compete(repo, issue, command, factory, count=2, rounds=3, timeout=30, sources=None):
    from concurrent.futures import ThreadPoolExecutor
    from ..sandbox import git

    if not 1 <= count <= 16 or not 1 <= rounds <= 10 or not 0 < timeout <= 3600:
        raise ValueError("expected 1–16 attempts, 1–10 rounds and timeout in (0, 3600]")
    revision = git(repo, "rev-parse", "HEAD").strip()

    def worker(number):
        return attempt(repo, revision, issue, command, factory(number), number, rounds, timeout, sources)

    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(worker, range(count)))
