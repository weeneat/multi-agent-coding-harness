# Multi-agent coding harness

Run from this directory on Linux with Python 3.10+ and Git. Try `python3 -m unittest tests.test_cli -v` for an isolated repair, or `python3 -m unittest -v` for all tests.

Use only trusted repos and commands. Git worktrees and process limits do not confine potentially hostile code.

```sh
python3 -m code_harness /path/to/repo request.json python3 -m pytest -q
```

The initial JSON request takes path, old and new strings. Only committed files are visible. Review stdout before applying any patch.

Inspect ranked navigation with `python3 -m unittest tests.test_index -v`.

Run `python3 -m unittest tests.test_edit tests.test_feedback` to try batch validation, unified hunks and failure extraction.

For role replay, see `python3 -m unittest tests.test_cli.CLI.test_roles`. Provide issue, plan and replies in JSON, or issue and a model command argv.

Try `python3 -m unittest tests.test_cli.CLI.test_parallel` for a two-candidate race. A scripts array supplies one replay per attempt.
