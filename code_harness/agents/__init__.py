import json
import os
import signal
import subprocess
from tempfile import TemporaryFile


def provider(argv, timeout=120):
    """Adapt a trusted JSON-in, JSON-out model CLI."""
    def ask(request):
        with TemporaryFile() as result:
            proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=result,
                                    start_new_session=True)
            try:
                proc.communicate(json.dumps(request).encode(), timeout=timeout)
            finally:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
            if proc.returncode:
                raise ValueError(f"model exited {proc.returncode}")
            result.seek(0)
            data = result.read(1048577)
            if len(data) > 1048576:
                raise ValueError("model response exceeds 1 MiB")
            return json.loads(data)
    return ask
