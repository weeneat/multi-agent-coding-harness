import json
import os
import signal
import subprocess
from tempfile import TemporaryFile


def provider(argv, timeout=120):
    """Adapt a trusted JSON-in, JSON-out model CLI."""
    def ask(request):
        with TemporaryFile() as result:
            proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=result,
                                    start_new_session=True)
            try:
                proc.communicate(json.dumps(request).encode(), timeout=timeout)
            finally:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
            if proc.returncode:
                raise ValueError(f"model exited {proc.returncode}")
            result.seek(0)
            data = result.read(1048577)
            if len(data) > 1048576:
                raise ValueError("model response exceeds 1 MiB")
            return json.loads(data)
    return ask


def ask(model, stats, role, instruction, **data):
    request = dict(role=role, instruction=instruction, **data)
    response = model(request)
    stats["bytes"] += len(json.dumps(request).encode()) + len(json.dumps(response).encode())
    return response


def plan_files(model, stats, tree, issue, attempt):
    from ..indexer import index, repo_map, slices

    records = index(tree)
    plan = ask(model, stats, "planner",
               "Return only a JSON object mapping 1-3 source paths to definition start "
               "lines or 0 for the first 80 lines. Never edit tests.",
               issue=issue, attempt=attempt, map=repo_map(records))
    return slices(tree, records, plan)


def code(model, stats, issue, attempt, context, feedback):
    from ..editor.unified import parse

    reply = ask(model, stats, "coder",
                "Return only a JSON array of {path, old, new} using unique full lines "
                "including indentation from original sources, or a JSON string of unified "
                "hunks with --- a/ and +++ b/ headers. No debug prints or test edits.",
                issue=issue, attempt=attempt, sources=context, feedback=feedback)
    if isinstance(reply, str):
        return parse(reply)
    if not isinstance(reply, list):
        raise ValueError("expected edit list or patch")
    return reply
