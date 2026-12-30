# How the coding harness works

Start with [chapter 001](001-e5e02704de1b.md). A developer has uncommitted work and a broken function in Git. Which version should a repair change? Chapters 002–006 build the smallest working answer. Each subsequent chapter documents one commit in dependency order.

For a shorter first pass, read [the complete pagination trace](SYSTEM.md). Then choose a question.

* **Why did a child survive after the command ended?** Read [004](004-ac1024bbb64e.md) and [041](041-9f08cb91000f.md) together.
* **How can the editor reject a bad second file without changing the first?** Follow [010](010-2c0412bb6644.md), [011](011-8bf639a8f01a.md) and [015](015-3518f7c621c8.md).
* **What survives a retry?** Start with [018](018-2eeb661749e2.md) and continue through [022](022-00bfd8000a8d.md).
* **Why does the first candidate sometimes need three proposals?** Compare [023](023-d62b28acacfa.md), [032](032-e5a562bfdd40.md), [035](035-fa3dc1635797.md) and [043](043-18420cf13b81.md).

## How to read a chapter

Line numbers refer to that chapter’s Git snapshot unless a parent or later revision is identified. For example, `git show 4d19c91:code_harness/sandbox/__init__.py | nl -ba` reveals the first checkout implementation without changing your files. For later changes use `git diff be60bac ac1024b -- code_harness/sandbox/runner.py`. Try the prediction questions before reading their answers.

The chapters distinguish historical measurements, fresh checks and proposed experiments. Read [the original measurement method](../perf/METHOD.md) before comparing timings. A fixture median includes its setup, checks and cleanup. When fixtures differ, dividing their medians cannot establish a speedup.

## Coverage

Full history through `18420cf13b81ce32c9281e39fb4b6e8ade3499ca`, in reverse topological log order. 43 of 43 chapters on disk. First unfinished revision — none.

## From a dirty checkout to a verified edit

| Chapter | Topic | Full commit |
|---|---|---|
| [001](001-e5e02704de1b.md) | define repair path and acceptance cases | `e5e02704de1bd1baf20685bf75890c7f5e31d992` |
| [002](002-4d19c917cb92.md) | clean up detached edits after exceptions | `4d19c917cb9277deea787ded9c0af39715dbd674` |
| [003](003-be60bac6cb39.md) | bound CPU memory and wall time | `be60bac6cb3961e239d4edb24516c8c7c94a4df2` |
| [004](004-ac1024bbb64e.md) | reap descendants on timeout and ordinary exit | `ac1024bbb64eeea8ea9f9e3d5f3dbbe12e9bd82b` |
| [005](005-adc893cc238b.md) | test a single exact repair in a disposable tree | `adc893cc238b6db764b7baa3709815aa39456d18` |
| [006](006-eadbdaa0439a.md) | print a tested diff or a failure diagnostic | `eadbdaa0439a4e1d5e4849f2839b616913f78a0d` |

## From Python source to repair feedback

| Chapter | Topic | Full commit |
|---|---|---|
| [007](007-2d4e82fbfaad.md) | extract nested signatures calls and imports | `2d4e82fbfaad9e4c88e2817c8f2a5fa94b0f9fc8` |
| [008](008-aea99776c4eb.md) | rank tracked modules by inbound import degree | `aea99776c4eb88271b0ab7fc12fb48279ca6acab` |
| [009](009-71320e08c278.md) | bound the map and select exact definition slices | `71320e08c2781e2eee1a7e10f5360603ae35ed8f` |
| [010](010-2c0412bb6644.md) | match shifted lines and reject ambiguous anchors | `2c0412bb6644296627534003896cee7e343af0ea` |
| [011](011-8bf639a8f01a.md) | validate whole batches before writing | `8bf639a8f01a6b880905a3c81494220d2922db85` |
| [012](012-c88858844019.md) | parse counted unified hunks into bounded edits | `c88858844019951b1d702904bc43475fff238f51` |
| [013](013-41afbb468cba.md) | extract failure locations assertions and locals | `41afbb468cbae43c45bbb47d63bb3287237b2870` |

## From one proposal to competing workers

| Chapter | Topic | Full commit |
|---|---|---|
| [014](014-434274e6d5a1.md) | reject test paths and new debug calls | `434274e6d5a11773ea1bc9ef77e25bc2af761631` |
| [015](015-3518f7c621c8.md) | reject side effects even when tests exit zero | `3518f7c621c8c2e4e91f05dd31f80c2e75c38cb2` |
| [016](016-57e27bb0b1ff.md) | exchange JSON with a local model command | `57e27bb0b1ff1bac10ae382069f94e7ad2a57fad` |
| [017](017-bf21968c7c92.md) | constrain plans and track request and reply bytes | `bf21968c7c92d43091bc09a67419f2a003d17db1` |
| [018](018-2eeb661749e2.md) | retry failed edits from a clean pinned checkout | `2eeb661749e22dd66779d78f835aca09fffab4a9` |
| [019](019-ca9606f92eda.md) | run role replays and command providers | `ca9606f92edac36e21ce25e0aeefc16f97b9115a` |
| [020](020-b23c51d64f84.md) | detect consecutive failures and inject a strategy hint | `b23c51d64f849d529218efd63c53d3d306e1908f` |
| [021](021-fd2e880f2b57.md) | rank passing patches across two parallel workers | `fd2e880f2b57aa4455ecf19a9d486b2cfd9fd4d0` |
| [022](022-00bfd8000a8d.md) | emit the best diff and per-attempt diagnostics | `00bfd8000a8d5434ab23817981608c0b6cb3ad22` |

## Bugs that expose missing checks

| Chapter | Topic | Full commit |
|---|---|---|
| [023](023-d62b28acacfa.md) | seed pagination intervals and rolling windows | `d62b28acacfad1e5c7ec84ab889cfde23018d147` |
| [024](024-16779f567224.md) | seed keyword generator and schema migrations | `16779f567224ba4222aad9f89ad02ad4434468ed` |
| [025](025-f829274a7b8b.md) | seed thread coroutine and callback isolation | `f829274a7b8b4099977b55a5891d29fff9c99eac` |
| [026](026-4672bd991f85.md) | seed UTF-8 framing settings and extensions | `4672bd991f85973499dc76ad1393115f633691fa` |
| [027](027-2d3a19a9555e.md) | seed snapshot aliasing cache misses and negative bins | `2d3a19a9555e70903f838a4f0ba19f35428e4299` |
| [028](028-68f3efad8722.md) | preserve blank hunk rows and Git line endings | `68f3efad87226c11ed5a3f5cf24a3cd051f93adf` |
| [029](029-2ec50b86a426.md) | reject swapped debug calls and unittest paths | `2ec50b86a426c3b314728743735f07ace48104e7` |
| [030](030-bf617ebe4cee.md) | keep a winning peer when a provider times out | `bf617ebe4cee9729fe68ac4814c13f90d3e57a63` |

## Building a fair comparison

| Chapter | Topic | Full commit |
|---|---|---|
| [031](031-67438b21e43d.md) | materialize clean seeded Git repositories | `67438b21e43d94da89ab95321e1312e86c834d45` |
| [032](032-e5a562bfdd40.md) | replay identical first proposals with and without feedback | `e5a562bfdd409a09e012973caaa0b8aea08a80fe` |
| [033](033-0fee70bbe94b.md) | require red seeds and independent reference patches | `0fee70bbe94b82c98f07abfaf10feb2b5b93a6f8` |
| [034](034-a35a5fc32da6.md) | reject incomplete runs and false greens | `a35a5fc32da6891f3323ac7a9a5554725a832f39` |
| [035](035-fa3dc1635797.md) | compute solve rates iterations cycles and cost | `fa3dc1635797eb76abe18131b427f4c6cdcf287f` |
| [036](036-1a7c466d99b4.md) | run named workloads and archive unique JSON reports | `1a7c466d99b419cf6697e847d6421f9e5dcf34b8` |

## Provider integration, regression tests and delivery

| Chapter | Topic | Full commit |
|---|---|---|
| [037](037-ecc352be3cad.md) | adapt local chat completions to the role protocol | `ecc352be3caddeb4f5a46e927e1ca41702a0ab7d` |
| [038](038-eaae99273e4e.md) | verify CPU termination and bound noisy output | `eaae99273e4e69a31b4b2c679d84569f80ce109b` |
| [039](039-99919e83179b.md) | accept Git diff headers and verify round trips | `99919e83179b782f03187362379ed8f42097024f` |
| [040](040-ce6d18ef381f.md) | verify staged host edits survive Git overrides | `ce6d18ef381fbe2b063d3429b5184551411b6f62` |
| [041](041-9f08cb91000f.md) | let the supervisor clean up after Ctrl-C | `9f08cb91000f2bdf75eb092d85f1669e879baf75` |
| [042](042-119b9a9c1832.md) | record runtime conditions and enforce timing failures | `119b9a9c18321c50ccdfdf4b897102cc6bd97505` |
| [043](043-18420cf13b81.md) | publish paired offline results and runnable demo | `18420cf13b81ce32c9281e39fb4b6e8ade3499ca` |

## Finish the walkthrough

Use [the end-to-end trace and exercise](SYSTEM.md) to connect the architecture to the two archived runs. It follows one issue through the planner, coder, verifier and selector, and explains which checks a changed retry budget would break.

## Workspace and verification

The Git index and tracked working files had no pending changes when the guide began. The untracked `04_agentic_multi_agent_coding_harness.pdf` is a pre-existing project brief outside the selected history. There were no untracked implementation files. The guide itself is new, unstaged documentation. Local ignored benchmark scratch outputs are separate from the two committed reports.

The structural check below inspects commit markers and changed-path mentions. It cannot establish correctness of a trace or reproduce a measurement. The explanations were checked against the historical source, test and report snapshots. Fresh checks included small language probes and recomputing both saved summaries from candidate rows. No historical checkout, full test run, benchmark rerun or model call was needed to write the guide.

```sh
python3 ~/.codex/skills/project-explain/scripts/history.py check --through 18420cf13b81ce32c9281e39fb4b6e8ade3499ca
```
