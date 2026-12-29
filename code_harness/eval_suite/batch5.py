"""Shared mutable state, sentinel values and negative numbers."""

CASES = [
    ("snapshot", "Make board rows independent and freeze prior snapshots across edits.", {
        "board.py": "def create(n):\n    return [[0] * n] * n\n",
        "game.py": "from board import create\n\ndef play(n):\n    cells = create(n)\n"
                   "    before = cells.copy()\n    cells[0][0] = 1\n    return before, cells\n",
        "test_game.py": "from game import play\n\ndef test_edit():\n    before, after = play(2)\n"
                        "    assert before == [[0, 0], [0, 0]]\n"
                        "    assert after == [[1, 0], [0, 0]]\n",
    }, [
        dict(path="board.py", old="    return [[0] * n] * n",
             new="    return [[0] * n for _ in range(n)]"),
        dict(path="game.py", old="    before = cells.copy()",
             new="    before = [row.copy() for row in cells]"),
    ]),
    ("missing", "Cache zero counts. Only None denotes a missing count.", {
        "lookup.py": "def load(cache, key):\n    return cache.get(key) or None\n",
        "counts.py": "from lookup import load\n\ndef count(cache, key, default):\n"
                     "    n = load(cache, key)\n    return n or default\n",
        "test_counts.py": "from counts import count\n\ndef test_count():\n"
                          "    assert count({'x': 0}, 'x', 9) == 0\n"
                          "    assert count({}, 'x', 9) == 9\n"
                          "    assert count({'x': 2}, 'x', 9) == 2\n",
    }, [
        dict(path="lookup.py", old="    return cache.get(key) or None", new="    return cache.get(key)"),
        dict(path="counts.py", old="    return n or default",
             new="    return default if n is None else n"),
    ]),
    ("bins", "Use floor division for negative samples in fixed-width histogram bins.", {
        "buckets.py": "def bucket(value, width):\n    return int(value / width)\n",
        "hist.py": "from buckets import bucket\nfrom collections import Counter\n\n"
                   "def hist(values, width):\n    return Counter(bucket(x, width) for x in values)\n",
        "test_hist.py": "from hist import hist\n\ndef test_bins():\n"
                        "    assert hist([-3, -2, -1, 0, 2], 2) == {-2: 1, -1: 2, 0: 1, 1: 1}\n"
                        "    assert hist([], 2) == {}\n",
    }, [
        dict(path="buckets.py", old="    return int(value / width)", new="    return value // width"),
    ]),
]
