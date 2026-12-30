# 030 · bf617eb · Keep a passing peer after a model timeout

`loop: keep a winning peer when a provider times out (W5-02c)`

Commit `bf617ebe4cee9729fe68ac4814c13f90d3e57a63` · Parent `2ec50b86a426`

[← 029](029-2ec50b86a426.md) · [Reading order](INDEX.md) · [031 →](031-67438b21e43d.md)

Attempt zero’s planner times out. Attempt one returns a passing patch. Will the CLI still receive it? In the parent, retrieving results can raise the first worker’s exception even if the second has already finished.

## Follow the exception across the worker boundary

`code_harness/orchestrator/__init__.py` lines 53–65 pin the revision, call a factory for each worker and consume `pool.map` as a list. A worker’s exception is stored with its pending result. Iteration retrieves results in input order and re-raises an outstanding exception at that position. Catching it only around the final list construction would lose the partially assembled list.

Lines 4 and 18–44 instead handle `subprocess.TimeoutExpired` inside the attempt. The real command provider uses `communicate` with a deadline and cleans up its process group in `finally`. The exception reaching the orchestrator becomes a fixed feedback message, `model response timed out`. The supervised test runner already translates a test deadline into status 124. These failures enter the history through different branches.

With one round, attempt zero records a failure, discards its tree and returns an empty patch. Attempt one selects `a.py`, proposes `x = 1` and passes `true`. The selector (47–50) skips the empty patch, so the returned winner is 1. With more rounds a failed planner leaves `context` unset, so planning repeats. A coder timeout after successful planning retains the selected context.

## Check the failure detector

`tests/test_loop.py` lines 62–74 raise the exception directly when the attempt number is zero. The winner assertion catches the original propagation failure, while `true` isolates orchestration from program semantics. This test never waits for an actual timeout. It also cannot catch an exception in the factory itself, which is evaluated outside `attempt`.

`docs/perf/029-w5-02c.md` and `docs/RESUME.md` report 31 suite passes and a 75.3503 ms historical median for this simulated race. Handling a fixed message is cheap. A real retry can consume another full provider deadline, and collection waits for all workers. In hindsight, deterministic replay in chapter 032 removes real model latency from the benchmark.

**Run for this guide.** This read-only inspection confirmed the ordering in the historical source.

```sh
git show bf617eb:code_harness/orchestrator/__init__.py | sed -n '30,44p'
```

As predicted, the command showed that both exception branches reach the same signature and history updates.

## Predict and transfer

1. What do two successive model timeouts count as?
2. If both attempts finish without patches, who wins?

**Answers.** 1. Two failures and one detected cycle, because the normalized messages match. 2. The selector returns `None`.

<!-- project-explain: bf617ebe4cee9729fe68ac4814c13f90d3e57a63 -->
