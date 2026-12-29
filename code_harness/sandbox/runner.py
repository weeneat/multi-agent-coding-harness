import os
import signal
import subprocess
import sys
from tempfile import TemporaryFile

from . import environment

BOOT = """
import os, resource, sys
for cap, n in zip((resource.RLIMIT_AS, resource.RLIMIT_CPU, resource.RLIMIT_FSIZE),
                  (int(sys.argv[1]), int(sys.argv[2]), 8 << 20)):
    resource.setrlimit(cap, (n, n))
os.execvp(sys.argv[3], sys.argv[3:])
"""


def run(root, command, timeout=30, memory=512, cpu=15):
    argv = [sys.executable, "-I", "-c", BOOT, str(memory << 20), str(cpu), *command]
    with TemporaryFile() as log:
        proc = subprocess.Popen(argv, cwd=root, start_new_session=True, env=environment(),
                                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        try:
            code = proc.wait(timeout)
        except subprocess.TimeoutExpired:
            code = 124
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
        log.seek(max(0, log.tell() - 65536))
        return code, log.read(65536).decode(errors="replace")
