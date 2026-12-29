# Offline acceptance · 2026-12-30

**Retries recovered nine deliberately incomplete first candidates.** They also nearly doubled the serialized traffic and increased verification work. Both modes eventually saw a complete scripted fix for every task. A live model could behave differently.

## Reproduce

Run `python3 -m unittest -v`, then `./bench.sh` twice. The CLI also accepts a subset such as `./bench.sh pages tasks`. Archived results at code revision `119b9a9` include [run 1](results/run-1.json) and [run 2](results/run-2.json). The earlier smoke run at `1a7c466` had the same solve counts and nine cycles, with a 5.43 ms worktree median. It is excluded from the final timing sample.

| Per run, 15 tasks | Single shot | AST planner + feedback |
|---|---:|---:|
| Pass@1 | 6/15 | 15/15 |
| Pass@3 | 15/15 | 15/15 |
| Test rounds | 45 | 72 |
| Repeated failures detected | 0 | 9 |
| Mean rounds in selected candidate | 1.0 | 2.2 |
| JSON request + reply bytes | 40,015 | 79,083 |
| Estimated tokens per solved task | 667 | 1,318 |
| Candidate wall seconds, run 1 | 10.36 | 14.07 |
| Candidate wall seconds, run 2 | 10.42 | 14.00 |

Pass@k here means at least one passing candidate among the first k in fixed order. Pass@1 in the full mode allows retries within candidate zero. Every task runs all three candidates even after success, with up to two live at once. The winner minimizes patch bytes then candidate index. Equal reference patches favor the earlier candidate, even if it used more rounds. Token estimates divide all three candidates' serialized JSON bytes by four and then by solved tasks. These are proxies, including JSON escaping and excluding provider wrapping. No model tokenizer or billing data was available.

## Workload and checks

The 15 tiny Git repositories each have two or three production modules and one pytest case, often with several assertions. They cover boundary errors, API migrations, thread and coroutine overlap, encoding and shared state. They are authored examples. Nine need two edits. Six need one. A separate fixture check enumerated every subset in fresh directories. All 15 originals and 18 partial repairs failed, all 15 complete repairs passed.

For each task, require a red control and a green control using independent string substitution. Reject a winning diff that differs from that reference. Check expected failure statuses, cycle counts, unchanged host bytes, Git status and worktree registrations. Each test supervisor also checks that the original process group has disappeared before returning. The 117 candidate checks plus 30 controls per run completed without observed group or host leaks. This does not cover escaped sessions or abrupt supervisor death.

The baseline supplies all fixture source to the coder. The full path computes a ranked map and retrieves the first lines of the planned modules. Both run the same verifier. Candidate zero starts with only the first edit until a repeated failure produces a hint. Candidate one starts with the last edit until failure. Candidate two always proposes both. On a single-edit task each is complete immediately. This controls first proposals and **cannot isolate an accuracy effect of AST retrieval**. The rates check control flow. The fixed script has access to the solution.

## Timing and limits

Linux i7-10750H, affinity 0–11, 7.6 GiB RAM, Python 3.14.4, pytest 9.0.2, Git 2.53.0, tmpfs /tmp. The modes alternate order by task. Timings sum the wall time spent in competition, including startup of Git, Python, the supervisor and pytest. Fixture creation, red/green controls and post-run validation are separate. Both runs used warm filesystem caches. No claim about cold storage or inference latency follows from these two runs.

One lifecycle sample per task measures worktree add and forced removal around the red control, excluding test execution. Medians were 5.80 and 5.29 ms. Pooled range was 5.03–6.91 ms, median 5.59 ms across 30 samples, below 150 ms. The target is a median, not a tail guarantee. Large checkouts and concurrent worktree churn need separate measurements. Per-step allocator peaks and bytecode observations are in [the reports](RESUME.md). The controller's allocator peak excludes subprocess RSS. ptrace restrictions prevented syscall counts.

## Failure detection

* The final 44-test suite passed without skips. It exercises actual CPU exhaustion, address-space rejection, output truncation, a sleeping descendant, a leader exiting early, Ctrl-C, staged host edits and a two-worker barrier. The README demo produced an applicable patch.
* At `1a7c466`, five separate temporary source copies each had one deliberately broken check. Removing the post-test diff comparison failed test_mutation. Skipping worktree removal failed test_failure. Disabling signature equality failed test_cycle. Skipping reference comparison failed test_validation. Allowing duplicate anchors failed test_anchor. Each command ran with fresh caches and exited 1 at the intended assertion.
* With Python Random(8731), 1,000 trials chose a contiguous slice of 2–40 distinct numbered assignment lines. Replacement matched an independent list splice every time. Doubling each input made all 1,000 anchors ambiguous and all were rejected.
* An unknown workload returned nonzero. A synthetic exactly-150 ms result failed the strict threshold and retained a failed subset report. The CLI writes separate timestamped files for subsets and full runs.
