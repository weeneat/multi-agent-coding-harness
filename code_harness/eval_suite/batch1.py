"""Boundaries and indexing."""

CASES = [
    ("pages", "Page numbers start at one. Include all rows, including short last pages.", {
        "bounds.py": "def start(page, size):\n    return page * size\n",
        "pager.py": "from bounds import start\n\ndef page(rows, n, size):\n"
                    "    i = start(n, size)\n    return rows[i:i + size - 1]\n",
        "test_pages.py": "from pager import page\n\ndef test_pages():\n"
                         "    assert page('abcde', 1, 2) == 'ab'\n"
                         "    assert page('abcde', 3, 2) == 'e'\n"
                         "    assert page('abcde', 4, 2) == ''\n",
    }, [
        dict(path="bounds.py", old="    return page * size", new="    return (page - 1) * size"),
        dict(path="pager.py", old="    return rows[i:i + size - 1]", new="    return rows[i:i + size]"),
    ]),
    ("leases", "A lease is active from its start up to, but excluding, its expiry.", {
        "lease.py": "def expired(now, end):\n    return now > end\n",
        "access.py": "from lease import expired\n\ndef active(now, start, end):\n"
                     "    return now > start and not expired(now, end)\n",
        "test_access.py": "from access import active\n\ndef test_interval():\n"
                          "    assert [t for t in range(6) if active(t, 2, 4)] == [2, 3]\n"
                          "    assert not active(2, 2, 2)\n",
    }, [
        dict(path="lease.py", old="    return now > end", new="    return now >= end"),
        dict(path="access.py", old="    return now > start and not expired(now, end)",
             new="    return now >= start and not expired(now, end)"),
    ]),
    ("windows", "Return all contiguous full windows of positive width, including the last.", {
        "offsets.py": "def offsets(n, width):\n    return range(n - width)\n",
        "rolling.py": "from offsets import offsets\n\ndef windows(s, width):\n"
                      "    return [s[i:i + width] for i in offsets(len(s), width)]\n",
        "test_rolling.py": "from rolling import windows\n\ndef test_windows():\n"
                           "    assert windows('abc', 2) == ['ab', 'bc']\n"
                           "    assert windows('abc', 3) == ['abc']\n"
                           "    assert windows('abc', 4) == []\n",
    }, [
        dict(path="offsets.py", old="    return range(n - width)",
             new="    return range(n - width + 1)"),
    ]),
]
