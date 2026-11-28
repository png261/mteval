"""
MR-based mutant killing.

For every mutant (enabled through its Mull environment variable) and every metamorphic
pair, run the source and follow-up inputs and apply the pair's MR oracle:

  - timeout on either execution          -> timeout   (stored in ``timeouts``)
  - killed by a signal or an exit code
    different from the original program  -> crash     (stored in ``crashes``)
  - MR violated on the outputs           -> kill      (stored in ``kills``)

Pairs whose MR already fails on the original program are false alarms; they are
reported in ``invalid_pairs`` and never count as kills.

The output follows the MTEval ``mutants_all.json`` schema, so ``Subject`` and the
mutation metrics (MS_mt, MR_div, MR_FDR, ...) read it directly.
"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

from mteval.mutation.mull import MullMutant
from mteval.mutation.oracles import Oracle, get_oracle


@dataclass
class PairSpec:
    """One metamorphic test pair: commands for the source and follow-up executions."""
    pair_id: int
    mr: str
    cmd_src: List[str]
    cmd_fol: List[str]
    stdin_src: Optional[str] = None
    stdin_fol: Optional[str] = None


@dataclass
class RunResult:
    returncode: Optional[int]
    stdout: str
    timed_out: bool = False


@dataclass
class MutantResult:
    index: int
    mutant: MullMutant
    kills: List[int] = field(default_factory=list)
    crashes: List[int] = field(default_factory=list)
    timeouts: List[int] = field(default_factory=list)
    kill_types: Dict[str, str] = field(default_factory=dict)

    @property
    def status(self) -> str:
        if self.kills:
            return "killed"
        if self.crashes or self.timeouts:
            return "crashed"
        return "survived"

    def to_record(self) -> Dict[str, Any]:
        m = self.mutant
        return {
            "id": self.index,
            "mid": self.index,
            "mutant_id": m.mutant_id,
            "operator": m.mutator,
            "file": m.file,
            "line": m.line,
            "col": m.column,
            "replacement": m.replacement,
            "status": self.status,
            "kills": self.kills,
            "crashes": self.crashes,
            "timeouts": self.timeouts,
            "kill_types": self.kill_types,
        }


def _run(cmd: Sequence[str], stdin: Optional[str], env: Dict[str, str], timeout: float,
         cwd: Optional[Path]) -> RunResult:
    try:
        proc = subprocess.run(list(cmd), input=stdin, capture_output=True, text=True, errors="replace",
                              timeout=timeout, env=env, cwd=str(cwd) if cwd else None)
        return RunResult(proc.returncode, proc.stdout)
    except subprocess.TimeoutExpired:
        return RunResult(None, "", timed_out=True)


class MRMutantKiller:
    """
    :param oracles: MR label -> oracle name or callable ``(out_src, out_fol) -> bool``.
    :param default_oracle: oracle used for MRs not listed in ``oracles``.
    :param timeout_sec: per-execution timeout.
    :param workers: number of mutants executed in parallel.
    :param base_env: environment for all runs (defaults to a copy of os.environ).
    """

    def __init__(
        self,
        oracles: Optional[Dict[str, Union[str, Oracle]]] = None,
        default_oracle: Union[str, Oracle] = "equal",
        timeout_sec: float = 10.0,
        workers: int = 1,
        cwd: Optional[Path] = None,
        base_env: Optional[Dict[str, str]] = None,
    ):
        import os
        self.oracles = {k: get_oracle(v) for k, v in (oracles or {}).items()}
        self.default_oracle = get_oracle(default_oracle)
        self.timeout_sec = timeout_sec
        self.workers = max(1, int(workers))
        self.cwd = cwd
        self.base_env = dict(base_env) if base_env is not None else os.environ.copy()

    def _oracle(self, mr: str) -> Oracle:
        return self.oracles.get(mr, self.default_oracle)

    def _run_pair(self, pair: PairSpec, env: Dict[str, str]) -> Tuple[RunResult, RunResult]:
        a = _run(pair.cmd_src, pair.stdin_src, env, self.timeout_sec, self.cwd)
        b = _run(pair.cmd_fol, pair.stdin_fol, env, self.timeout_sec, self.cwd)
        return a, b

    def baseline(self, pairs: List[PairSpec]) -> Tuple[Dict[int, Tuple[Optional[int], Optional[int]]], List[int]]:
        """Run pairs on the original program. Returns (exit codes per valid pair, invalid pair ids)."""
        codes: Dict[int, Tuple[Optional[int], Optional[int]]] = {}
        invalid: List[int] = []
        for p in pairs:
            a, b = self._run_pair(p, self.base_env)
            if a.timed_out or b.timed_out or not self._oracle(p.mr)(a.stdout, b.stdout):
                invalid.append(p.pair_id)
            else:
                codes[p.pair_id] = (a.returncode, b.returncode)
        return codes, invalid

    def _kill_one(self, index: int, mutant: MullMutant, pairs: List[PairSpec],
                  base_codes: Dict[int, Tuple[Optional[int], Optional[int]]]) -> MutantResult:
        env = dict(self.base_env)
        env[mutant.mutant_id] = "1"
        res = MutantResult(index=index, mutant=mutant)
        for p in pairs:
            if p.pair_id not in base_codes:
                continue
            a, b = self._run_pair(p, env)
            pid = p.pair_id
            if a.timed_out or b.timed_out:
                res.timeouts.append(pid)
                res.kill_types[str(pid)] = "timeout"
            elif (a.returncode, b.returncode) != base_codes[pid]:
                res.crashes.append(pid)
                res.kill_types[str(pid)] = f"crash_rc_{a.returncode}_{b.returncode}"
            elif not self._oracle(p.mr)(a.stdout, b.stdout):
                res.kills.append(pid)
                res.kill_types[str(pid)] = "mr_violation"
        return res

    def run(self, mutants: List[MullMutant], pairs: List[PairSpec],
            progress: Optional[Callable[[int, int], None]] = None) -> Dict[str, Any]:
        base_codes, invalid = self.baseline(pairs)
        results: List[Optional[MutantResult]] = [None] * len(mutants)

        def job(i: int) -> None:
            results[i] = self._kill_one(i, mutants[i], pairs, base_codes)
            if progress:
                progress(i, len(mutants))

        if self.workers == 1:
            for i in range(len(mutants)):
                job(i)
        else:
            with ThreadPoolExecutor(max_workers=self.workers) as ex:
                list(ex.map(job, range(len(mutants))))
        return {"mutants": [r.to_record() for r in results if r is not None], "invalid_pairs": invalid,
                "n_pairs": len(pairs)}


def minimal_mutants(records: List[Dict[str, Any]]) -> List[Any]:
    """
    Dynamic minimal mutant set (Ammann et al., ICST 2014): among killed mutants, keep one
    representative of every kill set that has no strict subset among the other kill sets.
    """
    by_set: Dict[frozenset, Any] = {}
    for r in records:
        k = frozenset(r.get("kills", []))
        if k and k not in by_set:
            by_set[k] = r["id"]
    sets = list(by_set)
    return [by_set[s] for s in sets if not any(o < s for o in sets)]


def write_mutation_outputs(run_result: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    """
    Write MTEval artifacts:
      mutants_all.json         per-mutant kills / crashes / timeouts
      mutant_subsumption.json  minimal mutant set
      mutation_report.json     killed / survived summary
    Returns the summary.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = run_result["mutants"]
    minimal = minimal_mutants(records)
    status_counts: Dict[str, int] = {}
    for r in records:
        status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1
    n = len(records)
    summary = {
        "n_mutants": n,
        "n_pairs": run_result.get("n_pairs"),
        "invalid_pairs": run_result.get("invalid_pairs", []),
        "status_counts": status_counts,
        "mutation_score_mr": status_counts.get("killed", 0) / n if n else 0.0,
        "mutation_score_with_crashes": (status_counts.get("killed", 0) + status_counts.get("crashed", 0)) / n if n else 0.0,
        "n_minimal_mutants": len(minimal),
        "survived": [r["mutant_id"] for r in records if r["status"] == "survived"],
    }
    with open(out_dir / "mutants_all.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    with open(out_dir / "mutant_subsumption.json", "w", encoding="utf-8") as f:
        json.dump({"n_killable_mutants": sum(1 for r in records if r["kills"]),
                   "n_minimal_mutants": len(minimal), "minimal_mutants": minimal}, f, indent=2)
    with open(out_dir / "mutation_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary
