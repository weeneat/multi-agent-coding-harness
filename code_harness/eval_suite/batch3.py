"""Deterministically interleaved work. Tests do not sleep or depend on scheduling luck."""

CASES = [
    ("threads", "Keep each request ID local to the thread serving that request.", {
        "current.py": "import threading\n\nstate = type('State', (), {})()\n",
        "handler.py": "from current import state\n\ndef serve(key, barrier):\n"
                      "    state.key = key\n    barrier.wait(timeout=2)\n    return state.key\n",
        "test_handler.py": "from concurrent.futures import ThreadPoolExecutor\n"
                           "from threading import Barrier\nfrom handler import serve\n\n"
                           "def test_overlap():\n    gate = Barrier(2)\n"
                           "    with ThreadPoolExecutor(2) as pool:\n"
                           "        assert list(pool.map(serve, 'ab', [gate, gate])) == ['a', 'b']\n",
    }, [
        dict(path="current.py", old="state = type('State', (), {})()", new="state = threading.local()"),
    ]),
    ("tasks", "Keep user IDs separate across concurrent coroutines on one thread.", {
        "session.py": "import contextvars\n\nuser = None\n",
        "service.py": "import asyncio, session\n\nasync def handle(uid):\n"
                      "    session.user = uid\n    await asyncio.sleep(0)\n    return session.user\n",
        "test_service.py": "import asyncio\nfrom service import handle\n\n"
                           "async def run():\n    return await asyncio.gather(handle(1), handle(2))\n\n"
                           "def test_users():\n    assert asyncio.run(run()) == [1, 2]\n",
    }, [
        dict(path="session.py", old="user = None", new="user = contextvars.ContextVar('user')"),
        dict(path="service.py", old="    session.user = uid\n    await asyncio.sleep(0)\n    return session.user",
             new="    session.user.set(uid)\n    await asyncio.sleep(0)\n    return session.user.get()"),
    ]),
    ("callbacks", "Each queued callback should remember its own item when invoked later.", {
        "jobs.py": "def jobs(items):\n    return [lambda: x for x in items]\n",
        "dispatch.py": "from jobs import jobs\n\ndef drain(items):\n"
                       "    return [f() for f in jobs(items)]\n",
        "test_dispatch.py": "from dispatch import drain\n\ndef test_jobs():\n"
                            "    assert drain([1, 3, 2]) == [1, 3, 2]\n"
                            "    assert drain([]) == []\n",
    }, [
        dict(path="jobs.py", old="    return [lambda: x for x in items]",
             new="    return [lambda x=x: x for x in items]"),
    ]),
]
