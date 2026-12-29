import argparse
import json
from pathlib import Path
import subprocess
import sys

from .editor import repair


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
        code, output = repair(args.repo.resolve(), edit, args.command)
    except (ValueError, TypeError, SyntaxError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(output, file=sys.stderr if code else sys.stdout, end="")
    return int(bool(code))


if __name__ == "__main__":
    sys.exit(main())
