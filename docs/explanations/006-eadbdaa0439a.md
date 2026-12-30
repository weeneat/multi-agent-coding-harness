# 006 · eadbdaa · Can a shell save stdout directly as a patch?

`cli: print a tested diff or a failure diagnostic (W1-04)`

Commit `eadbdaa0439a4e1d5e4849f2839b616913f78a0d` · Parent `adc893cc238b`

[← 005](005-adc893cc238b.md) · [Reading order](INDEX.md) · [007 →](007-2d4e82fbfaad.md)

You redirect a repair command into `fix.patch`. The request names `a.py` and asks to replace `x = 0` with `x = 1`. What lands in that file if the requested line is missing? The parent returned a Python tuple. This revision translates it into an operating-system interface.

## Track three ways to finish

`README.md` lines 3–11 give the prerequisites, trust warning and invocation. `python3 -m code_harness` runs `code_harness/__main__.py`. Lines 10–17 parse repository and request paths, then leave the remaining argument vector to the test program. Thus `python3 -m pytest -q` is four arguments. Parsing or joining it again as a shell string would risk changing quoted expressions. Omitting the command triggers a usage error.

On lines 18–22 the controller reads JSON before checkout, so the request can live in an untracked host file. It passes an absolute repository path, the decoded dictionary and the command to `repair`. Lines 23–28 distinguish these outcomes.

| Event | Stream and content | CLI status |
|---|---|---|
| Command accepts the edit | stdout contains the diff with no extra newline | 0 |
| Command fails, even by timeout | stderr contains the captured log | 1 |
| Missing match raises `ValueError` | argparse writes usage and error to stderr | 2 |

`int(bool(code))` collapses nonzero command statuses. The exception handler also converts malformed JSON, argument type errors, invalid syntax, OS failures and checked subprocess errors into parser errors. A shell opening `fix.patch` for redirection can still truncate an existing file before Python starts.

## Inspect a real process boundary

`tests/test_cli.py` lines 8–21 reuse the seed repository, write two requests and capture separate text streams from fresh CLI interpreters with a ten-second guard. The good case checks status and `+x = 1`. The bad case checks nonzero status and `match` in stderr. Extra chatter on stdout could still pass these substring checks.

Proposed read-only experiment at this revision.

```sh
git show eadbdaa:code_harness/__main__.py | grep -nE 'parser.error|print\(|return int'
```

Expect two error sites, one stream-selecting print and one conversion. The parser errors exit before the print. `docs/perf/005-w1-04.md` lines 3–9 and `docs/RESUME.md` record six passing tests. The median 189.1806 ms includes both CLI launches. Only one reaches verification, unlike the prior two-trial test.

## Predict and transfer

1. What does a raw command status of 124 become?
2. What would a caller need to distinguish runtime failures reliably?

**Answers.** 1. CLI status 1. 2. A separate structured diagnostic carrying the original status and failure stage. The next milestone first helps locate the source to edit.

<!-- project-explain: eadbdaa0439a4e1d5e4849f2839b616913f78a0d -->
