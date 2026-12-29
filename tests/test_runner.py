import sys
from unittest import TestCase

from code_harness.sandbox.runner import run


class Limits(TestCase):
    def test_caps(self):
        py = [sys.executable, "-c"]
        check = "import resource as r; print(r.getrlimit(r.RLIMIT_CPU), r.getrlimit(r.RLIMIT_AS))"
        self.assertEqual(run(".", py + [check], cpu=2, memory=64),
                         (0, "(2, 2) (67108864, 67108864)\n"))
        self.assertIn("MemoryError", run(".", py + ["bytearray(2**27)"], memory=64)[1])
        self.assertEqual(run(".", ["sleep", "3"], timeout=0.08)[0], 124)

    def test_descendants(self):
        from pathlib import Path
        spawn = ("import subprocess, time; "
                 "print(subprocess.Popen(['sleep', '5']).pid, flush=True); ")
        for tail, expected in [("time.sleep(5)", 124), ("", 0)]:
            code, pid = run(".", [sys.executable, "-c", spawn + tail], timeout=0.3)
            self.assertEqual(code, expected)
            self.assertFalse(Path("/proc", str(int(pid))).exists())

    def test_cpu(self):
        import signal
        code, _ = run(".", [sys.executable, "-c", "while True: pass"], cpu=1, timeout=8)
        self.assertEqual(code, -signal.SIGKILL)

    def test_output(self):
        command = [sys.executable, "-c", "print('a' * 100000 + 'end')"]
        self.assertEqual(run(".", command), (0, "a" * 65532 + "end\n"))

    def test_interrupt(self):
        import signal
        import subprocess
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import time

        with TemporaryDirectory() as tmp:
            marker = Path(tmp) / "pid"
            child = ("import os,time; "
                     f"open({str(marker)!r}, 'w').write(str(os.getpid())); time.sleep(2)")
            wrapper = ("from code_harness.sandbox.runner import run; "
                       f"run('.', {[sys.executable, '-c', child]!r}, timeout=0.6)")
            with subprocess.Popen([sys.executable, "-c", wrapper],
                                  stderr=subprocess.DEVNULL) as controller:
                for _ in range(150):
                    if marker.exists() and marker.stat().st_size:
                        break
                    time.sleep(0.01)
                pid = int(marker.read_text())
                controller.send_signal(signal.SIGINT)
                self.assertNotEqual(controller.wait(timeout=3), 0)
                self.assertFalse(Path(f"/proc/{pid}").exists())
