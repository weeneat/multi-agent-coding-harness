from ..agents import code, plan_files
from ..agents.feedback import summarize
from ..agents.verify import verify
from ..sandbox import checkout


def attempt(repo, revision, issue, command, model, number=0, rounds=3, timeout=30):
    stats = dict(attempt=number, revision=revision, bytes=0, failures=[], patch="")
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
            stats["failures"].append(feedback)
    return stats
