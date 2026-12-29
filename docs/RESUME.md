# Engineering evidence

## Demonstrated work

- Built a Python Planner–Coder–Verifier harness with two parallel Git worktrees, AST navigation and reversible multi-file edits.
- Measured 5.59 ms median worktree creation plus teardown over 30 small tmpfs samples on an i7-10750H.
- Detected nine repeated failures per run across 15 scripted repairs and verified cleanup under CPU, memory and wall limits.

## Targets

15–20 red-to-green tasks, median checkout plus teardown under 150 ms, no observed host changes or surviving test group members.

## Skills

Linux process groups and subreapers (W1-02b/d), Git isolation (W1-01/b), Python AST and graph ranking (W2), diff validation (W3), JSON model adapters (W4), concurrent orchestration (W5), paired benchmarking and fault injection (W6).

## Evidence log

Focused measurements include fixture and assertion costs. Each linked report records the full test count and scope.

- 2026-12-30 [W1-01](perf/001-w1-01.md) sandbox: clean up detached edits after exceptions. tests.test_tree.Isolation.test_failure passed, median 14.1146 ms locally including checks. Full suite 1 passed.

- 2026-12-30 [W1-02a](perf/002-w1-02a.md) runner: bound CPU memory and wall time. tests.test_runner.Limits.test_caps passed, median 228.2014 ms locally including checks. Full suite 2 passed.

- 2026-12-30 [W1-02b](perf/003-w1-02b.md) runner: reap descendants on timeout and ordinary exit. tests.test_runner.Limits.test_descendants passed, median 400.5549 ms locally including checks. Full suite 3 passed.

- 2026-12-30 [W1-03](perf/004-w1-03.md) editor: test a single exact repair in a disposable tree. tests.test_edit.Edit.test_repair passed, median 238.3431 ms locally including checks. Full suite 5 passed.

- 2026-12-30 [W1-04](perf/005-w1-04.md) cli: print a tested diff or a failure diagnostic. tests.test_cli.CLI.test_demo passed, median 189.1806 ms locally including checks. Full suite 6 passed.

- 2026-12-30 [W2-01](perf/006-w2-01.md) index: extract nested signatures calls and imports. tests.test_index.Symbols.test_nested passed, median 0.5144 ms locally including checks. Full suite 7 passed.

- 2026-12-30 [W2-02a](perf/007-w2-02a.md) index: rank tracked modules by inbound import degree. tests.test_index.Graph.test_order passed, median 12.0113 ms locally including checks. Full suite 8 passed.

- 2026-12-30 [W2-02b](perf/008-w2-02b.md) index: bound the map and select exact definition slices. tests.test_index.Graph.test_budget passed, median 8.2708 ms locally including checks. Full suite 9 passed.

- 2026-12-30 [W3-01a](perf/009-w3-01a.md) editor: match shifted lines and reject ambiguous anchors. tests.test_edit.Edit.test_anchor passed, median 7.479 ms locally including checks. Full suite 10 passed.

- 2026-12-30 [W3-01b](perf/010-w3-01b.md) editor: validate whole batches before writing. tests.test_edit.Edit.test_batch passed, median 14.8111 ms locally including checks. Full suite 11 passed.

- 2026-12-30 [W3-02](perf/011-w3-02.md) editor: parse counted unified hunks into bounded edits. tests.test_edit.Edit.test_unified passed, median 8.4871 ms locally including checks. Full suite 12 passed.

- 2026-12-30 [W3-03](perf/012-w3-03.md) feedback: extract failure locations assertions and locals. tests.test_feedback.Feedback.test_formats passed, median 0.4179 ms locally including checks. Full suite 13 passed.

- 2026-12-30 [W4-01a](perf/013-w4-01a.md) verifier: reject test paths and new debug calls. tests.test_guard.Guard.test_policy passed, median 10.6893 ms locally including checks. Full suite 14 passed.

- 2026-12-30 [W4-01b](perf/014-w4-01b.md) verifier: reject side effects even when tests exit zero. tests.test_guard.Guard.test_mutation passed, median 95.9051 ms locally including checks. Full suite 15 passed.

- 2026-12-30 [W4-02a](perf/015-w4-02a.md) agents: exchange JSON with a local model command. tests.test_model.Provider.test_command passed, median 99.1353 ms locally including checks. Full suite 16 passed.

- 2026-12-30 [W4-02b](perf/016-w4-02b.md) agents: constrain plans and track request and reply bytes. tests.test_model.Provider.test_roles passed, median 31.49 ms locally including checks. Full suite 17 passed.

- 2026-12-30 [W4-03](perf/017-w4-03.md) loop: retry failed edits from a clean pinned checkout. tests.test_loop.Loop.test_retry passed, median 251.7553 ms locally including checks. Full suite 18 passed.

- 2026-12-30 [W4-04](perf/018-w4-04.md) cli: run role replays and command providers. tests.test_cli.CLI.test_roles passed, median 151.2774 ms locally including checks. Full suite 19 passed.

- 2026-12-30 [W5-01](perf/019-w5-01.md) loop: detect consecutive failures and inject a strategy hint. tests.test_loop.Loop.test_cycle passed, median 419.63 ms locally including checks. Full suite 20 passed.

- 2026-12-30 [W5-02a](perf/020-w5-02a.md) loop: rank passing patches across two parallel workers. tests.test_loop.Loop.test_parallel passed, median 83.4866 ms locally including checks. Full suite 21 passed.

- 2026-12-30 [W5-02b](perf/021-w5-02b.md) cli: emit the best diff and per-attempt diagnostics. tests.test_cli.CLI.test_parallel passed, median 141.8832 ms locally including checks. Full suite 22 passed.

- 2026-12-30 [W6-01a](perf/022-w6-01a.md) cases: seed pagination intervals and rolling windows. tests.test_cases.Seeds.test_boundaries passed, median 0.6017 ms locally including checks. Full suite 23 passed.

- 2026-12-30 [W6-01b](perf/023-w6-01b.md) cases: seed keyword generator and schema migrations. tests.test_cases.Seeds.test_migrations passed, median 0.6331 ms locally including checks. Full suite 24 passed.

- 2026-12-30 [W6-01c](perf/024-w6-01c.md) cases: seed thread coroutine and callback isolation. tests.test_cases.Seeds.test_concurrency passed, median 0.6147 ms locally including checks. Full suite 25 passed.

- 2026-12-30 [W6-01d](perf/025-w6-01d.md) cases: seed UTF-8 framing settings and extensions. tests.test_cases.Seeds.test_formats passed, median 0.5782 ms locally including checks. Full suite 26 passed.

- 2026-12-30 [W6-01e](perf/026-w6-01e.md) cases: seed snapshot aliasing cache misses and negative bins. tests.test_cases.Seeds.test_state passed, median 0.6726 ms locally including checks. Full suite 27 passed.

- 2026-12-30 [W3-02b](perf/027-w3-02b.md) editor: preserve blank hunk rows and Git line endings. tests.test_edit.Edit.test_blank passed, median 9.079 ms locally including checks. Full suite 29 passed.

- 2026-12-30 [W4-01c](perf/028-w4-01c.md) verifier: reject swapped debug calls and unittest paths. tests.test_guard.Guard.test_swap passed, median 9.3655 ms locally including checks. Full suite 30 passed.

- 2026-12-30 [W5-02c](perf/029-w5-02c.md) loop: keep a winning peer when a provider times out. tests.test_loop.Loop.test_timeout passed, median 75.3503 ms locally including checks. Full suite 31 passed.

- 2026-12-30 [W6-02a](perf/030-w6-02a.md) bench: materialize clean seeded Git repositories. tests.test_bench.Bench.test_seed passed, median 25.2986 ms locally including checks. Full suite 32 passed.

- 2026-12-30 [W6-02b](perf/031-w6-02b.md) bench: replay identical first proposals with and without feedback. tests.test_bench.Bench.test_script passed, median 80.6642 ms locally including checks. Full suite 33 passed.

- 2026-12-30 [W6-02c](perf/032-w6-02c.md) bench: require red seeds and independent reference patches. tests.test_bench.Bench.test_oracle passed, median 624.2708 ms locally including checks. Full suite 34 passed.

- 2026-12-30 [W6-02d](perf/033-w6-02d.md) bench: reject incomplete runs and false greens. tests.test_bench.Bench.test_validation passed, median 0.4187 ms locally including checks. Full suite 35 passed.

- 2026-12-30 [W6-03](perf/034-w6-03.md) bench: compute solve rates iterations cycles and cost. tests.test_bench.Bench.test_metrics passed, median 0.3841 ms locally including checks. Full suite 36 passed.

- 2026-12-30 [W6-04a](perf/035-w6-04a.md) bench: run named workloads and archive unique JSON reports. tests.test_bench.Bench.test_unknown passed, median 0.3592 ms locally including checks. Full suite 37 passed.

- 2026-12-30 [W4-04b](perf/036-w4-04b.md) agents: adapt local chat completions to the role protocol. tests.test_chat.Chat.test_request passed, median 0.7125 ms locally including checks. Full suite 38 passed.

- 2026-12-30 [W1-02c](perf/037-w1-02c.md) runner: verify CPU termination and bound noisy output. tests.test_runner.Limits.test_output passed, median 69.1051 ms locally including checks. Full suite 40 passed.

- 2026-12-30 [W3-02c](perf/038-w3-02c.md) editor: accept Git diff headers and verify round trips. tests.test_edit.Edit.test_round_trip passed, median 80.5201 ms locally including checks. Full suite 41 passed.

- 2026-12-30 [W1-01b](perf/039-w1-01b.md) sandbox: verify staged host edits survive Git overrides. tests.test_tree.Isolation.test_staged passed, median 21.2354 ms locally including checks. Full suite 42 passed.

- 2026-12-30 [W1-02d](perf/040-w1-02d.md) runner: let the supervisor clean up after Ctrl-C. tests.test_runner.Limits.test_interrupt passed, median 696.1689 ms locally including checks. Full suite 43 passed.

- 2026-12-30 [W6-04b](perf/041-w6-04b.md) bench: record runtime conditions and enforce timing failures. tests.test_bench.Bench.test_limit passed, median 3.7375 ms locally including checks. Full suite 44 passed.

- 2026-12-30 [W6-04c](PERFORMANCE.md) Final acceptance at 119b9a9. 44 tests passed without skips. Two full scripted runs solved 15/15 at three candidates in both modes. First candidate passed 6/15 without feedback and 15/15 with retries. No live model measured.
