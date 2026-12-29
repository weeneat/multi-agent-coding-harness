"""Call sites left behind by API migrations."""

CASES = [
    ("retry", "Update retry callers for the new keyword-only delay in milliseconds.", {
        "delay.py": "def schedule(*, delay_ms):\n    return delay_ms\n",
        "client.py": "from delay import schedule\n\ndef retry(seconds):\n"
                     "    return schedule(delay=seconds)\n",
        "worker.py": "from delay import schedule\n\ndef retry():\n    return schedule(2)\n",
        "test_retry.py": "import client, worker\n\ndef test_delay():\n"
                         "    assert client.retry(0.25) == 250\n"
                         "    assert client.retry(0) == 0\n"
                         "    assert worker.retry() == 2000\n",
    }, [
        dict(path="client.py", old="    return schedule(delay=seconds)",
             new="    return schedule(delay_ms=seconds * 1000)"),
        dict(path="worker.py", old="    return schedule(2)", new="    return schedule(delay_ms=2000)"),
    ]),
    ("stream", "The row source is now a generator. Count rows and retain every record.", {
        "source.py": "def rows(text):\n    yield from text.splitlines()\n",
        "report.py": "from source import rows\n\ndef report(text):\n"
                     "    data = rows(text)\n    return sum(1 for _ in data), list(data)\n",
        "test_report.py": "from report import report\n\ndef test_report():\n"
                          "    assert report('a\\nb') == (2, ['a', 'b'])\n"
                          "    assert report('') == (0, [])\n",
    }, [
        dict(path="report.py", old="    data = rows(text)", new="    data = list(rows(text))"),
    ]),
    ("schema", "Write the new id field. Read both legacy uid records and new records.", {
        "writer.py": "def encode(key):\n    return {'uid': key}\n",
        "reader.py": "def decode(row):\n    return row['uid']\n",
        "test_schema.py": "from writer import encode\nfrom reader import decode\n\n"
                          "def test_schema():\n"
                          "    assert encode(0) == {'id': 0}\n"
                          "    assert decode(encode(7)) == 7\n"
                          "    assert decode({'uid': 1}) == 1\n"
                          "    assert decode({'id': 0, 'uid': 1}) == 0\n",
    }, [
        dict(path="writer.py", old="    return {'uid': key}", new="    return {'id': key}"),
        dict(path="reader.py", old="    return row['uid']",
             new="    return row['id'] if 'id' in row else row['uid']"),
    ]),
]
