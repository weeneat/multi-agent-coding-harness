# 007 · 2d4e82f · Where does a decorated method really begin?

`index: extract nested signatures calls and imports (W2-01)`

Commit `2d4e82fbfaad9e4c88e2817c8f2a5fa94b0f9fc8` · Parent `eadbdaa0439a`

[← 006](006-eadbdaa0439a.md) · [Reading order](INDEX.md) · [008 →](008-aea99776c4eb.md)

A file contains the following six lines. If you want the coder to see the whole method, should you send lines 5–6?

```python
import os, sys
from . import helper
class A:
 @staticmethod
 async def f(x: int = 1) -> str:
  return helper.g(x)
```

The parent needs a human-supplied filename and old text. This commit adds `scan` as a library function. The CLI still performs the earlier direct edit.

## Parse without running

In `code_harness/indexer/__init__.py` lines 4–10 and 29–33, `ast.parse` converts source into a tree whose nodes represent language constructs. Nothing imports `helper`. The inner function `visit` shares the three collections created by `scan`. Each recursive call receives its own scope string. Entering class `A` and then `f` builds `A.f`. Returning to a sibling restores the caller's scope naturally.

Lines 11–18 append the class before its children, giving `(3, 6, "class A")`. The method node starts at line 5. Taking the earliest decorator or definition yields 4. Dropping line 4 could change how an instance supplies arguments to the method. The reported end is inclusive. `ast.unparse` reconstructs readable arguments and return annotation, so the method label becomes `async def A.f(x: int=1) -> str`. That's a navigation label. A dotted name wouldn't be valid in a literal Python function declaration.

Lines 19–28 collect `os` and `sys` separately. A relative import with no module uses the alias name to produce `.helper`. The call contributes `("A.f", "helper.g")`. Sets deduplicate repeated mentions. They cannot tell which object `helper.g` would resolve to at runtime.

## Verify the range

Proposed experiment for `2d4e82f` using Python's parser alone.

```sh
python3 -I - <<'PY'
import ast
f = ast.parse("@staticmethod\nasync def f(): pass").body[0]
print(f.lineno, f.decorator_list[0].lineno, f.end_lineno)
PY
```

Expect `2 1 2`. A line search for `def` misses that first line and can also find text inside a string.

`tests/test_index.py` lines 6–15 assert both ranges, the import set and call membership. They would miss extra spurious calls. `docs/perf/006-w2-01.md` lines 3–9 and `docs/RESUME.md` record seven passing tests and a 0.5144 ms median for this in-memory fixture. Traversal visits each node, uses stack space with depth and spends extra time rendering expressions. Repository discovery comes next.

## Predict and transfer

1. What start line survives if line 4 becomes a blank line?
2. Can the call set supply call frequency?

**Answers.** 1. Line 5. 2. No. Even two identical call sites in the same scope collapse into one entry. Runtime counts need execution data.

<!-- project-explain: 2d4e82fbfaad9e4c88e2817c8f2a5fa94b0f9fc8 -->
