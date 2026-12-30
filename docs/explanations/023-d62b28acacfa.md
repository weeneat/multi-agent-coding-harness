# 023 · d62b28a · Make both ends of a range observable

`cases: seed pagination intervals and rolling windows (W6-01a)`

Commit `d62b28acacfad1e5c7ec84ab889cfde23018d147` · Parent `00bfd8000a8d`

[← 022](022-00bfd8000a8d.md) · [Reading order](INDEX.md) · [024 →](024-16779f567224.md)

Why does asking for page one of `'abcde'` with size two produce `'c'`? The parent can race scripts against a test command. Here the project gains its first reusable cases for finding out whether a proposed edit repairs the whole behavior.

## Reconstruct the three failures

`code_harness/eval_suite/batch1.py` stores four fields per tuple in `CASES`. The slug identifies a task, the issue describes the contract, the file dictionary holds source **strings**, and the edit list supplies full-line replacements. Importing the module builds data. The embedded tests only run if another step materializes and executes them.

* **Pages, lines 4–15.** One-based page 1 incorrectly starts at `1 * 2 = 2`. The slice ends at `2 + 2 - 1 = 3`, so it includes only index 2. Fixing just the start yields `'a'`, fixing just the stop yields `'cd'`. Together `(page - 1) * size` and `rows[i:i + size]` select `'ab'`. Python clips a slice past the end. The assertions for pages 3 and 4 therefore expect `'e'` and `''`.
* **Leases, lines 16–27.** The original inequalities accept times 3 and 4 for a lease from 2 to 4. Changing both comparisons to `>=` admits the start and makes the lease expired at the end. The comprehension must return `[2, 3]`. Equal endpoints must give an empty interval.
* **Windows, lines 28–39.** A width-two window on three characters may start at 0 or 1. Because `range` excludes its stop, `range(n - width)` loses index 1. Adding one includes it, admits one exact-fit window and yields none when width exceeds length. Materializing all string slices copies up to the width per window.

## What the test actually buys

`tests/test_cases.py` lines 6–10 unpack edits by dictionary insertion order, locate each unique anchor and compile the replacement in memory. This catches stale text and syntax errors. Even a wrong but syntactically valid inequality can pass. In hindsight, that gap motivates running each embedded test against both broken and repaired code.

`docs/RESUME.md` links `docs/perf/022-w6-01a.md`. The historical warm median for that structural test was 0.6017 ms, with 23 suite passes. Separate pytest checks recorded three failing originals, four failing partial fixes and three passing complete fixes.

**Run for this guide.** I checked the Python behavior behind `d62b28a` in a temporary directory. The command is self-contained.

```sh
python3 -I -c "print('abcde'[2:3], 'abcde'[0:2], list(range(3-2+1)))"
```

As predicted, the command showed `c ab [0, 1]` because all three stops are exclusive.

## Predict and transfer

1. Which page-one assertion catches the start-only repair?
2. If lease expiry were inclusive, which comparison should change?

**Answers.** 1. The expected `'ab'` differs from `'a'`. 2. Expiration would start only when `now > end`.

<!-- project-explain: d62b28acacfad1e5c7ec84ab889cfde23018d147 -->
