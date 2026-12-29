import hashlib
import json
import re

from ..agents import code, plan_files
from ..agents.feedback import summarize
from ..agents.verify import verify
from ..sandbox import checkout


def signature(feedback):
    text = json.dumps(feedback, sort_keys=True)
    stable = re.sub(r"/tmp/harness_[^/ ]+/attempt/|0x[0-9a-fA-F]+|\b[0-9.]+s\b", "#", text)
    return hashlib.sha256(stable.encode()).hexdigest()


def attempt(repo, revision, issue, command, model, number=0, rounds=3, timeout=30):
    stats = dict(attempt=number, revision=revision, bytes=0, cycles=0, failures=[], patch="")
    previous = None
    feedback, context = {}, None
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
            except (SyntaxError, ValueError) as error:
                feedback = {"message": str(error)[:1600]}
            current = signature(feedback)
            if current == previous:
                stats["cycles"] += 1
                feedback["hint"] = "Repeated failure. Reconsider the boundary or caller and change strategy."
            previous = current
            stats["failures"].append(feedback)
    return stats
