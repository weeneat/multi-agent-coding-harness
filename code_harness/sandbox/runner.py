import json
import os
import signal
import subprocess
import sys
from tempfile import TemporaryFile


BOOT = """
import os, resource, sys
for cap, n in zip((resource.RLIMIT_AS, resource.RLIMIT_CPU, resource.RLIMIT_FSIZE),
                  (int(sys.argv[1]), int(sys.argv[2]), 8 << 20)):
    resource.setrlimit(cap, (n, n))
os.execvp(sys.argv[3], sys.argv[3:])
"""


def supervise(command, timeout, memory, cpu):
    argv = [sys.executable, "-I", "-c", BOOT, str(memory << 20), str(cpu), *command]
    with TemporaryFile() as log:
        proc = subprocess.Popen(argv, start_new_session=True,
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
            while True:
                try:
                    os.waitpid(-proc.pid, 0)
                except ChildProcessError:
                    break
            try:
                os.killpg(proc.pid, 0)
            except ProcessLookupError:
                pass
            else:
                raise RuntimeError("test group survived")
        log.seek(max(0, log.tell() - 65536))
        return code, log.read(65536).decode(errors="replace")


def run(root, command, timeout=30, memory=512, cpu=15):
    from . import environment
    request = json.dumps([command, timeout, memory, cpu])
    with subprocess.Popen(
        [sys.executable, "-I", __file__], cwd=root, env=environment(),
        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, start_new_session=True,
    ) as supervisor:
        try:
            result, _ = supervisor.communicate(request)
        except KeyboardInterrupt:
            # Killing the supervisor here would orphan the separate test group.
            supervisor.communicate()
            raise
        if supervisor.returncode:
            raise subprocess.CalledProcessError(supervisor.returncode, supervisor.args)
    return tuple(json.loads(result))


if __name__ == "__main__":
    import ctypes
    if ctypes.CDLL(None).prctl(36, 1, 0, 0, 0):  # PR_SET_CHILD_SUBREAPER
        raise RuntimeError("cannot become a Linux child subreaper")
    print(json.dumps(supervise(*json.load(sys.stdin))))
