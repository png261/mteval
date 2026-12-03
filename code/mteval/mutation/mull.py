"""
Mull integration: discover mutants and read Mull's SQLite report.

How Mull works (https://github.com/mull-project/mull, docs/HowMullWorks.rst):
  1. The program is compiled with Mull's compiler plugin, e.g.
       clang -fpass-plugin=/usr/lib/mull-ir-frontend-<LLVM> -g -grecord-command-line prog.c -o prog
     Every mutation is injected into the binary behind a flag.
  2. A mutation is enabled at run time when an environment variable named after the
     mutant identifier is set (``getenv(<mutant_id>) != 0``).
  3. ``mull-runner --dry-run --reporters SQLite`` lists all mutants without running them.

MTEval does not use Mull's own test runner to decide kills: a metamorphic test has no
expected output, so kills are decided by the MR oracle (see ``mteval.mutation.killer``).
Mull is only used to generate the mutants and to enumerate their identifiers.
"""
import shutil
import sqlite3
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

# rust/mull-state/src/execution_status.rs
MULL_EXECUTION_STATUS = {
    0: "Invalid", 1: "Failed", 2: "Passed", 3: "Timedout", 4: "Crashed",
    5: "AbnormalExit", 6: "DryRun", 7: "FailFast", 8: "NotCovered",
}


@dataclass
class MullMutant:
    mutant_id: str
    mutator: str
    file: str
    line: int
    column: int
    end_line: Optional[int] = None
    end_column: Optional[int] = None
    replacement: Optional[str] = None
    mull_status: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def read_mull_sqlite(report_path: Path) -> List[MullMutant]:
    """Read mutants from a Mull SQLite report (table ``mutant``)."""
    report_path = Path(report_path)
    if not report_path.exists():
        raise FileNotFoundError(report_path)
    con = sqlite3.connect(str(report_path))
    try:
        con.row_factory = sqlite3.Row
        cols = {r["name"] for r in con.execute("PRAGMA table_info(mutant)")}
        if "mutant_id" not in cols:
            raise ValueError(
                f"{report_path} has no 'mutant_id' column; it was produced by an old Mull version. "
                "Re-run a recent mull-runner so mutants can be activated by identifier."
            )
        rows = con.execute("SELECT * FROM mutant").fetchall()
    finally:
        con.close()

    mutants, seen = [], set()
    for r in rows:
        mid = r["mutant_id"]
        if mid in seen:
            continue
        seen.add(mid)
        status = r["execution_status"] if "execution_status" in cols else None
        directory = r["directory"] if "directory" in cols else ""
        filename = r["filename"] or ""
        path = filename if not directory or Path(filename).is_absolute() else str(Path(directory) / filename)
        mutants.append(MullMutant(
            mutant_id=mid,
            mutator=r["mutator"],
            file=path,
            line=int(r["line_number"] or 0),
            column=int(r["column_number"] or 0),
            end_line=r["end_line_number"] if "end_line_number" in cols else None,
            end_column=r["end_column_number"] if "end_column_number" in cols else None,
            replacement=r["mutation_replacement"] if "mutation_replacement" in cols else None,
            mull_status=MULL_EXECUTION_STATUS.get(status, str(status)) if status is not None else None,
        ))
    return mutants


def discover_mutants(
    executable: Path,
    mull_runner: str = "mull-runner",
    report_dir: Optional[Path] = None,
    extra_args: Optional[List[str]] = None,
    timeout_sec: int = 3600,
) -> List[MullMutant]:
    """
    Enumerate the mutants compiled into ``executable`` with ``mull-runner --dry-run``.

    ``executable`` must be built with Mull's compiler plugin. ``mull_runner`` may be a
    versioned binary name such as ``mull-runner-17``.
    """
    if shutil.which(mull_runner) is None:
        raise FileNotFoundError(f"'{mull_runner}' not found on PATH. Install Mull: https://mull.readthedocs.io")
    out_dir = Path(report_dir) if report_dir else Path(tempfile.mkdtemp(prefix="mteval_mull_"))
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [mull_runner, "--dry-run", "--reporters", "SQLite", "--report-dir", str(out_dir),
           "--report-name", "mull_mutants", *(extra_args or []), str(executable)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec)
    report = out_dir / "mull_mutants.sqlite"
    if not report.exists():
        raise RuntimeError(f"mull-runner did not produce {report}.\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return read_mull_sqlite(report)
