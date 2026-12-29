import argparse
import json
from pathlib import Path
import subprocess
import sys

from .agents import provider
from .editor import repair
from .orchestrator import attempt
from .sandbox import git


def solve(repo, spec, command):
    if "issue" not in spec:
        return repair(repo, spec, command)
    if "model" in spec:
        model = provider(spec["model"])
    else:
        replies = iter(spec["replies"])

        def model(request):
            if request["role"] == "planner":
                return spec["plan"]
            return next(replies, spec["replies"][-1])

    head = git(repo, "rev-parse", "HEAD").strip()
    result = attempt(repo, head, spec["issue"], command, model,
                     rounds=spec.get("rounds", 3), timeout=spec.get("timeout", 30))
    patch = result.pop("patch")
    print(json.dumps(result), file=sys.stderr)
    return int(not patch), patch


def main():
    parser = argparse.ArgumentParser(description="Test a repair against committed HEAD")
    parser.add_argument("repo", type=Path)
    parser.add_argument("request", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command:
        parser.error("supply a test command")
    try:
        edit = json.loads(args.request.read_text())
        code, output = solve(args.repo.resolve(), edit, args.command)
    except (KeyError, IndexError, ValueError, TypeError, SyntaxError, OSError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    print(output, file=sys.stderr if code else sys.stdout, end="")
    return int(bool(code))


if __name__ == "__main__":
    sys.exit(main())
