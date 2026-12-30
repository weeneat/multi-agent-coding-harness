# Follow one bug from a failing assertion to a patch

[Reading order](INDEX.md) · [First chapter](001-e5e02704de1b.md) · [Check the measurements](043-18420cf13b81.md)

At `18420cf`, ask for the first two records of `"abcde"`. The code returns `"c"`. One proposed fix gives `"a"`, another gives `"cd"`, and the harness eventually returns a patch for `"ab"`. **Why keep the second failure when we already know the right answer?** It tells us which of two independent assumptions the proposal still gets wrong.

The [fixture](../../code_harness/eval_suite/batch1.py) supplies two production files and one test. The table is a hand trace of the actual expressions. Python slices include the start and exclude the stop.

| Version | Start for page 1, size 2 | Stop | Slice | Result |
|---|---:|---:|---|---|
| Seed | 1 × 2 = 2 | 2 + 2 − 1 = 3 | `[2:3]` | `"c"` |
| Fix page numbering | (1 − 1) × 2 = 0 | 0 + 2 − 1 = 1 | `[0:1]` | `"a"` |
| Fix stop only | 2 | 2 + 2 = 4 | `[2:4]` | `"cd"` |
| Fix both | 0 | 0 + 2 = 2 | `[0:2]` | `"ab"` |

The test also requires page 3 to contain just `"e"` and page 4 to be empty. These checks rule out a function that always returns the first two records. They leave negative page numbers unspecified.

## Two entry points share one engine

```text
Repair CLI                            Offline benchmark
issue, request, test argv             pages fixture, controls, scripted proposals
          │                                     │
          └──────────────────┬──────────────────┘
                     compete pins HEAD
                 ┌───────────┴───────────┐
                worker                 worker          at most two
                  │                      │
                  └── each owns a candidate and its retry history
                                     │
                         fresh checkout per round
                                     │
                   planner → selected text → coder ← latest failure
                                               │          ↑
                                      guard and editor    │
                                               │          │
                                   diff → tests → compare diff
                                               │
                                        passing patch
                                               │
                           smallest byte length, then lowest index
                                ┌──────────────┴─────────────┐
                            CLI stdout                benchmark validation
                          JSON on stderr               metrics and JSON file
```

The [repair CLI](../../code_harness/__main__.py) reads the request in the controller process. A single edit without an issue takes a shorter path through `repair` and `verify`. An issue goes through `solve`, which gives each candidate either its own replay iterator or a model command. The command receives one JSON document per call. The two model roles are requests with different instructions. The verifier is ordinary Python and Git logic. None of these roles requires a dedicated always-running service.

The [benchmark](../../code_harness/bench/checks.py) calls the same competition function directly. Before the race it creates a Git repo, requires the untouched test to fail and verifies the known fix with separate string replacement. It measures worktree entry and exit around the failing control, excluding the test body. In single-shot mode it gives the coder all source strings up front. In full mode the planner gets a map. Both modes use the same verification policy. For this trace, follow full candidate 0.

## What a worker owns

The [orchestrator](../../code_harness/orchestrator/__init__.py) resolves the commit once before dispatching work. Three candidates can run through two worker threads because the queue separates total work from concurrency. Each thread can wait while Git or a test process runs. A worker that starts late still checks out the same revision. A candidate is a proposal strategy. A round is one trip through its loop.

| State | Lifetime | Why it belongs there |
|---|---|---|
| Commit ID, issue, test command | Whole competition | Every candidate faces the same problem. |
| Selected source, previous signature, diagnostics, bytes | One candidate | A failure in another candidate cannot create a false repeat here. |
| Files, Git index, temporary test outputs | One round | A rejected write cannot change the next search anchor. |
| Winner string | After cleanup | The user can inspect the result without keeping a worktree. |

[Checkout](../../code_harness/sandbox/__init__.py) asks Git to materialize tracked files under a fresh private temporary directory. The checkout has a separate index and detached HEAD but shares Git objects. Uncommitted host edits are absent. There is no automatic merge. If the host advances after dispatch, check applicability against the pinned revision printed in diagnostics.

## How the planner and coder divide the work

The [indexer](../../code_harness/indexer/__init__.py) sees the chain `test_pages → pager → bounds`. Both `pager` and `bounds` receive one incoming import vote. Sorting by negative degree and then path puts `bounds.py` first. Definitions carry inclusive line ranges. The map is bounded to 1,499 UTF-8 bytes before JSON wrapping. The scanner also collects call spellings, which the ranking does not use.

The benchmark's [replay](../../code_harness/bench/__init__.py) already knows the edits and responds with `{"bounds.py": 0, "pager.py": 0}`. Zero selects up to 80 initial lines, capped at 4,096 bytes per file. All necessary lines fit here. A live planner might omit a file. Once `context` is populated the retry loop keeps that selection. A strategy hint cannot grant access to a missing path.

The coder initially proposes just the first replacement. The [verifier](../../code_harness/agents/verify.py) checks path membership, test naming conventions and the original inventory of debug calls. The [editor](../../code_harness/editor/__init__.py) checks canonical tracked files and unique right-trimmed line matches, accumulates changes in memory, then compiles every final text before writing. The caller can also supply a string of [counted unified hunks](../../code_harness/editor/unified.py). It becomes the same list of edits. A plan limits file membership. It does not restrict changes to the exact lines shown to the coder.

The verifier rejects extra debug call structures and an empty or dirty diff. It captures the patch **before** the test. Otherwise a command that silently deletes a failing test could cause that deletion to appear in a successful answer.

## What happens while the controller waits

The [Linux runner](../../code_harness/sandbox/runner.py) has three distinct responsibilities.

1. The controller sends parameters to a supervisor in another session. The supervisor becomes a subreaper so orphaned descendants can become its children.
2. A new group leader applies per-process limits and replaces itself with the test program. Defaults are 512 MiB virtual address space, 15 CPU seconds and 8 MiB regular-file size. The supervisor separately enforces a 30-second wall wait. Even a sleeping child can exceed it.
3. On normal exit or timeout the supervisor signals the test group, waits for the leader and adopted members, probes for a remaining group and returns a status and the final 64 KiB of combined output. A single controller interrupt can wait for this cleanup. See [chapter 041](041-9f08cb91000f.md).

Afterward the verifier compares both HEAD and the tracked diff. Stable files with a failing test produce feedback. A changed diff fails verification even if the test returned zero. The checkout disappears in either case.

## Why the first candidate takes three rounds

In [run 1](../results/run-1.json), lines 71–123, the first two failures of candidate 0 identify `test_pages.py`, line 4, with `'a' == 'ab'`. The [summarizer](../../code_harness/agents/feedback.py) reduces the log. The orchestrator normalizes incidental differences, hashes the result and compares it with the previous signature for this candidate. The second equal result earns a hint. Only then does replay supply both edits. Three identical failures would count twice. A sequence A, B, A would count zero.

| Candidate | Proposals in order | Cycles | Serialized bytes | Final diff |
|---|---|---:|---:|---:|
| 0 | start, start, both | 1 | 3,041 | 439 bytes |
| 1 | stop, both | 0 | 2,110 | 439 bytes |
| 2 | both | 0 | 1,245 | 439 bytes |

All three end at the same patch. The winner is **0**, even though 2 solved it with less work. The selector compares patch bytes and then index. It has no latency objective. The meaningful lines of that diff are shown here with Git metadata omitted.

```diff
-    return page * size
+    return (page - 1) * size
-    return rows[i:i + size - 1]
+    return rows[i:i + size]
```

For an equivalent repair request, the CLI saves the winning string, replaces the patches in the diagnostic rows with lengths, writes that JSON to stderr and prints the patch to stdout. For the benchmark the patch stays in each row. The validator compares all three rows against expected successes, failures and cycles. It then checks the seeded host after both modes and the benchmark publishes a uniquely named JSON file. A failed timing threshold still produces evidence and a nonzero exit.

## What the evidence supports

* [Chapter 043](043-18420cf13b81.md) recomputes the two saved runs. Full pass@1 allows three rounds. All 15 first candidates eventually passed because the replay knew the reference edits. Single-shot pass@1 was 6/15. Both reached 15/15 with three candidates. These numbers do not predict how a model will handle a new repository.
* Per full run the harness counted 79,083 serialized bytes across 15 tasks. The rough proxy is 79,083 ÷ 4 ÷ 15 = 1,318.05 tokens per solved task. The request counter advances after the provider returns. It misses calls that raise before returning. It also excludes transport wrapping. The optional chat adapter was tested with a stand-in.
* The historical suite recorded 44 passes. Worktree creation and removal had a pooled median of 5.59 ms on small tmpfs fixtures. The two full competitions totaled 14.07 and 14.00 seconds respectively across their 15 tasks, excluding controls. These are different measurements.
* Treat repos, test programs and providers as trusted. Git metadata, user privileges and network access are shared. Per-process limits cannot cap total descendant memory. A process escaping its group, abrupt supervisor death, a transient file mutation restored before comparison, or a custom test filename can evade these checks. A provider runs outside the test limits. Its 1 MiB response read cap does not cap temporary disk usage. Source and locals may leave the machine if the selected provider sends them.

## Exercise — remove one round

On paper, give full mode only **two** rounds while leaving all three candidates and both edits in place. What would happen to the pagination race, the winner and the saved benchmark? What if someone also changed the planner to return only `bounds.py`?

**Answer.** Candidate 0 would receive the hint at the end of its second failure and have no round left to act. Candidate 1 would still repair both files in round two. Candidate 2 would still solve immediately. Candidate 1 wins the size tie. Production selection can return that winner. The benchmark expects candidate 0 to succeed, so its current validator raises before a normal summary is written. Changing a budget changes the benchmark contract too.

With only `bounds.py`, a live coder proposing the second path would fail the guard. The fixed benchmark replay fails even earlier when it looks up the absent `pager.py` entry to check its anchor. Recovery would require a deliberate replanning policy and new tests for what may change between rounds.

[Return to the reading order](INDEX.md)
