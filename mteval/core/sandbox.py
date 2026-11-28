"""
Subprocess runner with timeouts, process-group cleanup and (on Linux) a memory limit.
"""

import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import Tuple, Dict, Optional

TIMEOUT_RETURNCODE = 124       # same convention as coreutils `timeout`
NOT_FOUND_RETURNCODE = 127     # command not found / not executable


class ExecutionSandbox:
    """
    Runs test executions with a wall-clock timeout. A timed-out command is killed together
    with its children (own process group). On Linux, memory_limit_mb is enforced with
    RLIMIT_AS; on other platforms it is not enforced. This is NOT a security sandbox.
    """

    def __init__(self, timeout_sec: int = 30, memory_limit_mb: int = 2048):
        self.timeout_sec = timeout_sec
        self.memory_limit_mb = memory_limit_mb

    def _preexec(self):
        if not (self.memory_limit_mb and sys.platform.startswith("linux")):
            return None
        limit = int(self.memory_limit_mb) * 1024 * 1024

        def apply() -> None:
            import resource
            resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
        return apply

    def run_command(self, cmd: list, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None) -> Tuple[int, str, str]:
        """
        Run a command. Returns (exit_code, stdout, stderr). Exit code is negative when the
        process was killed by a signal (e.g. -11 SIGSEGV), TIMEOUT_RETURNCODE (124) on timeout,
        NOT_FOUND_RETURNCODE (127) if the program cannot be started, -1 on other errors.
        """
        run_env = os.environ.copy()
        if env:
            run_env.update(env)

        try:
            proc = subprocess.Popen(
                cmd,
                cwd=str(cwd) if cwd else None,
                env=run_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                start_new_session=True,
                preexec_fn=self._preexec(),
            )
        except (FileNotFoundError, PermissionError) as e:
            return NOT_FOUND_RETURNCODE, "", str(e)
        except Exception as e:
            return -1, "", str(e)

        try:
            out, err = proc.communicate(timeout=self.timeout_sec)
            return proc.returncode, out, err
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, err = proc.communicate()
            return TIMEOUT_RETURNCODE, out or "", (err or "") + f"Execution timed out after {self.timeout_sec} seconds."
        except Exception as e:
            proc.kill()
            proc.communicate()
            return -1, "", str(e)
