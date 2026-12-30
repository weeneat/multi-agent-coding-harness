# 037 · ecc352b · Turn a chat response into a planner object

`agents: adapt local chat completions to the role protocol (W4-04b)`

Commit `ecc352be3caddeb4f5a46e927e1ca41702a0ab7d` · Parent `1a7c466d99b4`

[← 036](036-1a7c466d99b4.md) · [Reading order](INDEX.md) · [038 →](038-eaae99273e4e.md)

A server returns a chat reply whose text is `{"a.py": 1}`. Why would passing that text straight to the planner break selection? Parent `1a7c466` could launch any compatible JSON command. This commit supplies a command that translates between the harness and a chat server.

## Follow the nested JSON

The module entry point in `code_harness/agents/chat.py` lines 21–22 reads one JSON request from standard input. Its first argument names the model. A second optional argument overrides the loopback URL. The provider process runs separately from the server, which can keep weights loaded across calls.

In `complete` lines 7–13 the request’s instruction becomes the system message. The entire request, including the issue and any repository context, is serialized into the user message’s text. The outer object holds the model name and both messages. Encoding this object yields bytes for an HTTP POST with JSON content type. The endpoint receives whatever source and failure details the harness supplied, so endpoint choice matters.

Lines 14–18 use a 110-second socket timeout. The existing provider’s 120-second command timeout separately bounds the subprocess. The bridge asks for up to 1,048,577 bytes, one more than the allowed maximum. Reading only the maximum could conceal a longer response. The cap covers the outer JSON, including metadata.

The first decode produces a dictionary containing `choices`. The first choice’s message content is still a string. The second decode produces the plan dictionary. Finally `json.dumps` writes that value through stdout, where the provider decodes it. Omitting the second decode would leave the planner holding a string. The invariant is that each role receives its expected Python value regardless of transport.

## Test without a server

`tests/test_chat.py` lines 10–23 replace the module’s `urlopen` with an in-memory byte stream. Assertions check the plan, timeout, model, exact round trip of the user message and rejection of one excess byte. This leaves server compatibility and inference unverified. `docs/RESUME.md` records 38 passes. `docs/perf/036-w4-04b.md` reports 0.7125 ms median for the mocked test, with allocations for both JSON representations and the oversized fixture.

Try this proposed local experiment for `ecc352b`.

```sh
python3 - <<'PY'
import json
body = json.dumps({"content": json.dumps({"a.py": 1})})
value = json.loads(body)["content"]
print(type(value).__name__, type(json.loads(value)).__name__)
PY
```

Expect `str dict`. Hindsight — the final benchmark continues to use deterministic replay.

## Predict and transfer

1. Is exactly 1 MiB rejected by the size check?
2. What if a server surrounds the answer with Markdown fences?

**Answers.** 1. No, only larger reads fail the check. 2. The inner JSON parse fails. That response cannot become a plan.

<!-- project-explain: ecc352be3caddeb4f5a46e927e1ca41702a0ab7d -->
