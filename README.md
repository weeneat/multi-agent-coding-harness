# Multi-agent coding harness

Give the harness a local Python repository, an issue and a trusted test command. It tests proposed changes in disposable Git worktrees and writes the smallest passing diff to stdout. Your checkout, index and branch stay in place.

## Run the offline demo

Use Linux, Python 3.10+, Git and pytest. The controller uses the standard library. Only the benchmark and the projects under repair need their test dependencies. Run from the harness repository root.

```sh
python3 -m pytest --version
python3 -m unittest -v
./bench.sh pages
./bench.sh
```

The first workload seeds a pagination error in two modules. Each partial fix leaves a failing assertion. The full loop observes that failure, detects a repeated answer, restores the original checkout and tries both changes together. Each benchmark writes its own report in `.bench/`. No key or model download is required.

## Get a patch

This example builds a throwaway repo, proposes a wrong value first and retries from the original line. The second proposal should produce a one-line change. It is safe to leave the resulting directory for inspection.

```sh
demo=$(mktemp -d)
git init -q "$demo"
printf 'x = 0\n' > "$demo/value.py"
git -C "$demo" add value.py
git -C "$demo" -c user.name=demo -c user.email=demo@example.org commit --no-gpg-sign -qm seed
cat > "$demo/request.json" <<'JSON'
{
  "issue": "Set x to two",
  "plan": {"value.py": 0},
  "replies": [
    [{"path":"value.py","old":"x = 0","new":"x = 1"}],
    [{"path":"value.py","old":"x = 0","new":"x = 2"}]
  ]
}
JSON
python3 -m code_harness "$demo" "$demo/request.json" \
  python3 -c 'import value; assert value.x == 2' > "$demo/fix.patch"
git -C "$demo" apply --check fix.patch
cat "$demo/fix.patch"
```

The request and output are untracked in the host. Only the pinned commit is visible to tests. Exit 0 means a passing patch, 1 means no winner and 2 indicates a CLI error. The multi-role path prints a JSON diagnostic on stderr with revision, winner index, failures, iterations, cycles and serialized bytes. Review the patch against that revision. No patch is merged automatically.

* For one direct edit, supply only `path`, `old` and `new` at the top level.
* For a race, use `{"issue":"…","scripts":[{"plan":…,"replies":[…]}, …]}` with one script per candidate. Replies repeat the final item when exhausted. Replies can also be JSON strings containing unified diffs.
* Plans select 1–3 tracked Python files. Use a definition start line from the map or 0 for the first 80 lines. Each selection is capped at 4096 UTF-8 bytes. Edits use unique full-line anchors with indentation. Position may drift and trailing whitespace is ignored. Unified hunks require matching a/ and b/ paths, counts and unique nonblank old context. File creation, rename, binary patches and no-newline markers are unsupported.

## Use a model

Replace the script with a trusted command. This example requires a running local server accepting chat completions on port 8080. Substitute its model name. An optional endpoint URL follows the name.

```json
{
  "issue": "Page numbers start at one. Include short last pages.",
  "model": ["python3", "-m", "code_harness.agents.chat", "my-model"],
  "attempts": 3,
  "rounds": 3,
  "timeout": 30
}
```

```sh
python3 -m code_harness /path/to/repo request.json python3 -m pytest -q --showlocals
```

Each command runs in the controller's working directory and receives one JSON request on stdin. The planner sees role, instruction, issue, attempt and map. Return one plan object. The coder sees sources and feedback in place of the map. Return a JSON edit array or a quoted unified diff. Keep stdout free of logs. A custom command may wrap any model implementing this contract. Command responses are capped at 1 MiB and 120 seconds. The chat bridge was tested with a simulated HTTP response. Live inference quality and latency are unmeasured.

## Architecture and trust

```
                    pinned Git revision
                            |
               two concurrent workers at most
                            |
       AST import ranks -> planner -> definition slices
                                           |
                                +------> coder
                                |          |
                   feedback + hint    validate batch
                                |          |
                         failure <--- verifier ---> passing diff
                                           |             |
                              bounded test group    rank by bytes
                                                         |
                                                    print winner
```

Every retry gets a fresh checkout. The verifier protects common test paths, rejects additional debug calls and whitespace errors, runs the supplied command and compares tracked changes before and after it. The Linux supervisor limits each test process to 512 MiB virtual address space, 15 CPU seconds and 8 MiB per regular file. It keeps the final 64 KiB of combined output, kills the process group and reaps adopted children. Wall timeout defaults to 30 seconds per round.

**Use trusted repositories, model commands and test code.** Worktrees share Git metadata, filesystem access, environment and network privileges. The model command runs outside test limits. Review what source, logs and locals may be sent to the selected provider. Test protection is heuristic. Test files with unconventional names, semantic workarounds and descendants escaping their group are outside its guarantees. A hard kill of the supervisor or controller may require manual cleanup. Passing the configured command says nothing about untested behavior.

See [design](docs/DESIGN.md), [performance](docs/PERFORMANCE.md), and the [evidence log](docs/RESUME.md).

## Verified offline results

On 15 small seeded Python repositories, the single-shot script passed 6/15 with its first candidate. The full script passed 15/15 with its first candidate and up to three rounds. Both passed 15/15 with three candidates. The full loop detected nine repeated failures and ran 72 test rounds versus 45. The proposals are scripted from known repairs, so this measures recovery and cost. It cannot predict success with an unseen bug or a live model.

On this laptop, median worktree creation plus removal took 5.59 ms across 30 measurements on tmpfs. The [paired runs and failure checks](docs/PERFORMANCE.md) give scope and reproduction details.
