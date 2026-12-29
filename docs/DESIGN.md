# Repair a committed snapshot

Given a Git repo where `total(items)` drops the last item, a bug description and a trusted test command, return a reviewable patch against a named commit. A modified local total.py must stay modified. Run with Python 3.10+ on Linux, Git and the test dependencies of that project. The original five-page brief is in the workspace.

## Request path

```
repo HEAD ──> detached checkout per attempt ──> AST spans + import degrees
                                                     |
issue + compact map ──> Planner JSON paths ──> selected definitions
                                                     |
                feedback <── Verifier <── staged-in-memory edits <── Coder
                    |       hygiene + bounded tests                    ^
                    └──────────── restore checkpoint, retry ──────────┘
                            passing patches ──> rank ──> stdout
```

For the example the planner names total.py. The coder sees the implementation and returns a JSON list of {path, old, new} or a unified diff changing items[:-1] to items. The editor validates the complete batch, then writes only inside that attempt. A failure sends the assertion and location back to the coder. Each retry starts at the pinned base, so it never inherits partial edits. Stop on success or the attempt budget. Prefer smaller passing diffs, then earlier attempts. A bounded pool permits two concurrent trees. A local JSON replay makes the control flow repeatable. A command adapter can run a real model without storing credentials in the harness.

## Acceptance roadmap

Each row ends with a demo and review of the listed invariants. Detailed step results go in RESUME and perf/.

| IDs | Demo and threshold | Failure to exercise |
|---|---|---|
| W1-01..04 | Run a scripted repair in a disposable repo, print applicable diff, I1–2 | dirty host, exception, runaway child, memory limit |
| W2-01..02 | Index nested defs and imports, render ranked map under 1500 tokens, I3 | broken syntax, long signatures |
| W3-01..03 | Apply both formats, summarize failed tests, I4 | ambiguous anchors, malformed or invalid second file |
| W4-01..04 | Plan, code, verify via replay and command, I4–5 | test weakening, debug print, failed edit, invalid response |
| W5-01..02 | Detect second consecutive failure, choose smaller of two passing patches, I1–2 and I6 | repeated error, all fail |
| W6-01..04 | ./bench.sh on 15+ seeded multi-module bugs, I1–6 | unknown workload, false green, leaked tree, benchmark failure |

Substeps may use letter suffixes. Benchmark both single-shot and feedback modes at one and three candidates. Record solve rates, iterations, cycles, token estimates and worktree overhead (target median below 150 ms). A rate is an observation. Each seed must fail before repair and pass with its reference change. Review all results for isolation and incomplete runs.

## Invariants and limits

* I1. Only the detached checkout changes. Pin the revision, exclude Git environment overrides and clean up in finally. Compare host state and registered trees across errors.
* I2. Tests run with finite per-process CPU and address space, wall deadline and a fresh process group. Kill that group on exit. Check child PIDs and forced failures. Use an exec bootstrap to avoid running Python preexec_fn in worker threads.
* I3. Bound map bytes even for Unicode and omit whole entries at the boundary. Use import degree for cheap deterministic ranking. Byte count conservatively bounds ordinary byte-BPE text tokens. Symbol resolution is approximate for dynamic Python.
* I4. A bad patch produces no candidate. Require unique anchors, canonical tracked regular source paths, syntax checks and rollback. Test traversal, invalid code and multi-file failure.
* I5. No passing verdict without successful tests and unchanged reviewed diff. Reject test changes and debug calls. Check mutations during verification too.
* I6. Keep feedback local to each worker. Normalize noise before comparing consecutive errors. Rank only passing candidates and test tie breaking.
* Trust the repository, model command and test environment. Worktrees share Git metadata. Resource limits are per process. This is neither a hostile-code boundary nor a network or filesystem sandbox. No automatic merges, arbitrary binary edits or Docker dependency.

## Capacity estimate

Local inspection on 2026-12-30 found an i7-10750H, affinity 0–11, 7.6 GiB RAM, about 2.8 GiB available, 43 GiB swap mostly used, 3.9 GiB tmpfs /tmp, ext4 workspace and no leaf memory.max cap. Plan for two test leaders at 512 MiB virtual each plus Python controllers, indexes, descendants and two copies of tracked files. Example 25 MiB checkout needs about 50 MiB for two copies before caches. This estimate excludes the shared object store. Avoid large repos on a small tmpfs. Actual measurements follow in perf/.

## Delivery review at 119b9a9

All six milestones shipped. The [evidence log](RESUME.md) links the lettered steps and follow-up fixes in commit order. The [acceptance report](PERFORMANCE.md) records outcomes and failure experiments.

| Invariant | Evidence and remaining limit |
|---|---|
| I1 | Dirty and staged edits survived, fixture host snapshots and registration lists matched. No guarantee against hostile writes outside a checkout. |
| I2 | Runner tests enforced CPU, memory and wall limits and verified PID disappearance on normal, timeout and interrupted paths. Ctrl-C may wait for the remaining test deadline. |
| I3 | Unicode budget and selected spans passed. Map uses inbound degree, omits oversized entries and approximates import resolution. Calls record syntactic caller and callee names. |
| I4 | Counted hunks, unique line anchors, symlinks, invalid second files and Git round trips passed. Full validation precedes writes. A failed command discards the tree. |
| I5 | Test deletion during execution, debug call replacement, empty patches and protected paths were rejected. Conventional paths and syntax checks cannot prove semantic correctness. |
| I6 | Barrier proved overlap. Timeout of one provider did not erase a peer success. Repeated failures produced hints and a new checkout. Both paired runs caught nine cycles. |

The model boundary accepts local CLI adapters and a chat-completions HTTP adapter. The transport test uses a stand-in. Benchmarking a live provider, more languages and stronger OS isolation are separate future investigations.
