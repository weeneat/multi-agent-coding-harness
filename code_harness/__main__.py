import argparse
import json
from pathlib import Path
import subprocess
import sys

from .agents import provider
from .editor import repair
from .orchestrator import compete, winner


def solve(repo, spec, command):
    if "issue" not in spec:
        return repair(repo, spec, command)

    def factory(number):
        if "model" in spec:
            return provider(spec["model"])
        script = spec["scripts"][number] if "scripts" in spec else spec
        replies = iter(script["replies"])

        def model(request):
            if request["role"] == "planner":
                return script["plan"]
            return next(replies, script["replies"][-1])

        return model

    results = compete(repo, spec["issue"], command, factory,
                      spec.get("attempts", len(spec.get("scripts", [spec]))),
                      spec.get("rounds", 3), spec.get("timeout", 30))
    best = winner(results)
    patch = best["patch"] if best else ""
    for row in results:
        row["patch_bytes"] = len(row.pop("patch").encode())
    print(json.dumps(dict(winner=best and best["attempt"], results=results)), file=sys.stderr)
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
        if not isinstance(edit, dict):
            raise ValueError("expected JSON object")
        code, output = solve(args.repo.resolve(), edit, args.command)
    except (KeyError, IndexError, ValueError, TypeError, SyntaxError, OSError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    print(output, file=sys.stderr if code else sys.stdout, end="")
    return int(bool(code))


if __name__ == "__main__":
    sys.exit(main())
