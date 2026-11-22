"""
Metamorphic test pair runner.
"""

from pathlib import Path
from typing import Dict, Any, Tuple, Optional
from mteval.core.sandbox import ExecutionSandbox

class PairRunner:
    """Executes metamorphic source-followup pairs against compiled binaries."""

    def __init__(self, sandbox: Optional[ExecutionSandbox] = None):
        self.sandbox = sandbox or ExecutionSandbox()

    def run_pair(self, binary_path: Path, src_input: str, fol_input: str) -> Tuple[bool, Dict[str, Any]]:
        """Run source and follow-up inputs, returning success status and outputs."""
        c1, out1, err1 = self.sandbox.run_command([str(binary_path), src_input])
        c2, out2, err2 = self.sandbox.run_command([str(binary_path), fol_input])
        
        passed = (c1 == 0 and c2 == 0)
        return passed, {
            "src": {"code": c1, "stdout": out1, "stderr": err1},
            "fol": {"code": c2, "stdout": out2, "stderr": err2}
        }
