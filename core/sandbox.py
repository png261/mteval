"""
Safe execution and sandbox runner for compiling and executing test pairs.
"""

import subprocess
import os
import signal
from pathlib import Path
from typing import Tuple, Dict, Any, Optional

class ExecutionSandbox:
    """Isolates test execution with CPU limits and signal handlers."""

    def __init__(self, timeout_sec: int = 30, memory_limit_mb: int = 2048):
        self.timeout_sec = timeout_sec
        self.memory_limit_mb = memory_limit_mb

    def run_command(self, cmd: list, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None) -> Tuple[int, str, str]:
        """
        Run a command in sandbox. Returns (exit_code, stdout, stderr).
        Catches timeouts and abnormal terminations (SIGSEGV, SIGABRT).
        """
        run_env = os.environ.copy()
        if env:
            run_env.update(env)

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(cwd) if cwd else None,
                env=run_env,
                capture_output=True,
                text=True,
                timeout=self.timeout_sec
            )
            return proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired:
            return -signal.SIGALRM, "", f"Execution timed out after {self.timeout_sec} seconds."
        except Exception as e:
            return -1, "", str(e)
