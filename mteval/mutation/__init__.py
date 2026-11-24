"""
Mutation pipeline for metamorphic testing: Mull mutant discovery and MR-based killing.
"""
from mteval.mutation.mull import MullMutant, read_mull_sqlite, discover_mutants, MULL_EXECUTION_STATUS
from mteval.mutation.oracles import ORACLES, get_oracle, equal, equal_unordered_lines, make_numeric_close
from mteval.mutation.killer import (
    PairSpec,
    MRMutantKiller,
    MutantResult,
    minimal_mutants,
    write_mutation_outputs,
)

__all__ = [
    "MullMutant",
    "read_mull_sqlite",
    "discover_mutants",
    "MULL_EXECUTION_STATUS",
    "ORACLES",
    "get_oracle",
    "equal",
    "equal_unordered_lines",
    "make_numeric_close",
    "PairSpec",
    "MRMutantKiller",
    "MutantResult",
    "minimal_mutants",
    "write_mutation_outputs",
]
