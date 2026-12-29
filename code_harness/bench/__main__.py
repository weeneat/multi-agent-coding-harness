import json
import os
from pathlib import Path
import platform
from statistics import median
import sys
import time

from . import metrics
from .checks import evaluate
from ..eval_suite import CASES
from ..sandbox import git


def main(names):
    known = {case[0] for case in CASES}
    if len(known) != 15 or set(names) - known or len(names) != len(set(names)):
        raise SystemExit(f"expected distinct tasks from {sorted(known)}")
    run = dict(start=time.time_ns(), python=sys.version, system=platform.platform(),
               affinity=sorted(os.sched_getaffinity(0)), git=git(".", "--version").strip(),
               revision=git(".", "rev-parse", "HEAD").strip(), tasks=[])
    for i, case in enumerate(CASES):
        if not names or case[0] in names:
            task = evaluate(case, bool(i % 2))
            run["tasks"].append(task)
            print(f"{case[0]} checked, tree {task['worktree_ms']:.2f} ms", flush=True)
    ms = median(t["worktree_ms"] for t in run["tasks"])
    run["summary"] = {mode: metrics(run["tasks"], mode) for mode in ("single", "full")}
    run.update(median_ms=ms, passed=ms < 150)
    path = Path(".bench") / f"{'subset' if names else 'all'}-{run['start']}.json"
    path.parent.mkdir(exist_ok=True)
    with path.open("x") as output:
        json.dump(run, output, indent=2)
    print(json.dumps(run["summary"], indent=2), f"median {ms:.2f} ms", path)
    return int(not run["passed"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
