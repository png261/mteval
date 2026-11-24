"""coverage metrics (one module per metric)."""

from mteval.metrics.coverage.c_branch import BranchCoverage  # noqa: F401  (registers c_branch)
from mteval.metrics.coverage.c_func import FunctionCoverage  # noqa: F401  (registers c_func)
from mteval.metrics.coverage.c_stmt import StatementCoverage  # noqa: F401  (registers c_stmt)

__all__ = ["BranchCoverage", "FunctionCoverage", "StatementCoverage"]
