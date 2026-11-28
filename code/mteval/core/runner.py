"""
Metamorphic test pair runner.
"""

from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple
from mteval.core.sandbox import ExecutionSandbox

Oracle = Callable[[str, str], bool]


class PairRunner:
    """Executes metamorphic source-followup pairs against compiled binaries."""

    def __init__(self, sandbox: Optional[ExecutionSandbox] = None):
        self.sandbox = sandbox or ExecutionSandbox()

    def run_pair(
        self,
        binary_path: Path,
        src_input: str,
        fol_input: str,
        oracle: Optional[Oracle] = None,
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Run source and follow-up inputs.

        Returns (passed, details). ``passed`` means both executions exited with code 0 and,
        if an ``oracle(src_stdout, fol_stdout)`` is given (see mteval.mutation.oracles), the
        metamorphic relation holds. Without an oracle the relation is NOT checked
        (details["relation_checked"] is False).
        """
        c1, out1, err1 = self.sandbox.run_command([str(binary_path), src_input])
        c2, out2, err2 = self.sandbox.run_command([str(binary_path), fol_input])

        passed = (c1 == 0 and c2 == 0)
        relation_holds: Optional[bool] = None
        if oracle is not None and passed:
            relation_holds = bool(oracle(out1, out2))
            passed = relation_holds
        return passed, {
            "src": {"code": c1, "stdout": out1, "stderr": err1},
            "fol": {"code": c2, "stdout": out2, "stderr": err2},
            "relation_checked": oracle is not None,
            "relation_holds": relation_holds,
        }
