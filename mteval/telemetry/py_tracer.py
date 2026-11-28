"""
Execution-telemetry collector for Python programs under test.

Produces, per execution: line hit counts, branch-outcome hit counts, function
call counts and the ordered line trace — then assembles MR pairs into the
telemetry dict consumed by ``mteval.metrics`` (see ``metrics/_arms.py``).

Element universes (fixed for the whole pool, so all rows are aligned):
  * lines     : executable lines inside function / method bodies of the target
                files (module- and class-level code runs at import time, so it
                is excluded — otherwise every test would "miss" it).
  * functions : every function / method / lambda code object in the targets.
  * branches  : arcs (from_line -> to_line) leaving a line with >1 possible
                exit, as computed by coverage.py's static parser. Requires the
                ``coverage`` package; without it, branch data is empty.

Usage
-----
    import my_sut
    tracer = PyTracer([my_sut])                    # modules or file paths
    mgs = [
        MG(mr_id="MR1", source_id=0,
           source=lambda: my_sut.sin(0.3),
           followup=lambda: my_sut.sin(math.pi - 0.3),
           relation=lambda a, b: abs(a - b) < 1e-9),
        ...
    ]
    telemetry = tracer.collect(mgs)
"""

from __future__ import annotations

import inspect
import os
import sys
import threading
import traceback
from dataclasses import dataclass, field
from types import CodeType, ModuleType
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np

try:
    from coverage.parser import PythonParser
except Exception:  # pragma: no cover
    PythonParser = None  # type: ignore[assignment,misc]

Call = Callable[[], Any]


@dataclass
class MG:
    """One metamorphic group: a source run and its follow-up run under one MR."""
    mr_id: Any
    source_id: Any
    source: Union[Call, Sequence[Call]]
    followup: Union[Call, Sequence[Call]]
    relation: Optional[Callable[[Any, Any], bool]] = None  # R_out(src_out, fol_out)


@dataclass
class Profile:
    lines: np.ndarray
    branches: np.ndarray
    functions: np.ndarray
    trace: List[int] = field(default_factory=list)
    outputs: List[Any] = field(default_factory=list)
    error: Optional[str] = None


def _iter_code(code: CodeType):
    yield code
    for c in code.co_consts:
        if isinstance(c, CodeType):
            yield from _iter_code(c)


def _code_lines(code: CodeType) -> set:
    if hasattr(code, "co_lines"):
        return {ln for _, _, ln in code.co_lines() if ln is not None}
    import dis
    return {ln for _, ln in dis.findlinestarts(code) if ln is not None}


class PyTracer:
    def __init__(self, targets: Sequence[Union[str, ModuleType]]):
        files = []
        for t in targets:
            path = inspect.getsourcefile(t) if isinstance(t, ModuleType) else t
            if path is None:
                raise ValueError(f"cannot locate the source file of {t!r}")
            files.append(os.path.realpath(path))
        self.files = files

        self.line_keys: List[Tuple[str, int]] = []
        self.func_keys: List[Tuple[str, str, int]] = []
        self.branch_keys: List[Tuple[str, int, int]] = []
        self._first_line: Dict[str, Callable[[int], int]] = {}
        for f in files:
            self._index_file(f)
        self.line_idx = {k: i for i, k in enumerate(self.line_keys)}
        self.func_idx = {k: i for i, k in enumerate(self.func_keys)}
        self.branch_idx = {k: i for i, k in enumerate(self.branch_keys)}
        self._fileset = set(files)
        self._state: Optional[Profile] = None

    # ---------------------------------------------------------------- universe
    def _index_file(self, path: str) -> None:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        module_code = compile(src, path, "exec")
        body_lines = set()
        for code in _iter_code(module_code):
            if not (code.co_flags & inspect.CO_OPTIMIZED):  # module / class body
                continue
            self.func_keys.append((path, code.co_qualname if hasattr(code, "co_qualname")
                                   else code.co_name, code.co_firstlineno))
            lines = _code_lines(code)
            if code.co_name != "<lambda>":
                lines.discard(code.co_firstlineno)  # `def` line runs at import time
            body_lines |= lines

        if PythonParser is not None:
            p = PythonParser(text=src, filename=path)
            p.parse_source()
            stmts = set(p.statements)
            body_lines = {p.first_line(l) for l in body_lines} & stmts
            exits = p.exit_counts()
            branch_lines = {l for l, n in exits.items() if n > 1 and l in body_lines}
            for a, b in sorted(p.arcs()):
                if a in branch_lines:
                    self.branch_keys.append((path, a, b))
            self._first_line[path] = p.first_line
        else:
            self._first_line[path] = lambda l: l
        self.line_keys.extend((path, l) for l in sorted(body_lines))

    # ------------------------------------------------------------------ tracing
    def _global_trace(self, frame, event, arg):
        if event != "call":
            return None
        fn = os.path.realpath(frame.f_code.co_filename)
        if fn not in self._fileset:
            return None
        st = self._state
        code = frame.f_code
        key = (fn, getattr(code, "co_qualname", code.co_name), code.co_firstlineno)
        fi = self.func_idx.get(key)
        if fi is not None and not (code.co_flags & inspect.CO_GENERATOR and frame.f_lasti > 0):
            st.functions[fi] += 1
        fl = self._first_line[fn]
        last = [None]

        def local(frame, event, arg):
            if event == "line":
                ln = fl(frame.f_lineno)
                li = self.line_idx.get((fn, ln))
                if li is not None:
                    st.lines[li] += 1
                    st.trace.append(li)
                if last[0] is not None:
                    bi = self.branch_idx.get((fn, last[0], ln))
                    if bi is not None:
                        st.branches[bi] += 1
                last[0] = ln
            elif event == "return" and last[0] is not None:
                bi = self.branch_idx.get((fn, last[0], -code.co_firstlineno))
                if bi is not None:
                    st.branches[bi] += 1
            return local

        return local

    def run(self, calls: Union[Call, Sequence[Call]]) -> Profile:
        """Execute one side of an MG (one or several inputs, coverage unioned)."""
        calls = [calls] if callable(calls) else list(calls)
        st = Profile(np.zeros(len(self.line_keys), np.int64),
                     np.zeros(len(self.branch_keys), np.int64),
                     np.zeros(len(self.func_keys), np.int64))
        self._state = st
        old = sys.gettrace()
        sys.settrace(self._global_trace)
        threading.settrace(self._global_trace)
        try:
            for c in calls:
                try:
                    st.outputs.append(c())
                except Exception:
                    st.outputs.append(None)
                    st.error = traceback.format_exc(limit=3)
        finally:
            sys.settrace(old)
            threading.settrace(old)
            self._state = None
        return st

    # ------------------------------------------------------------- MR pairs
    def collect(self, mgs: Sequence[MG]) -> Dict[str, Any]:
        rows_l, rows_b, rows_f, traces = [], [], [], []
        mr_ids, source_ids, evaluated, passed = [], [], [], []
        for mg in mgs:
            ps, pf = self.run(mg.source), self.run(mg.followup)
            rows_l.append(np.stack([ps.lines, pf.lines]))
            rows_b.append(np.stack([ps.branches, pf.branches]))
            rows_f.append(np.stack([ps.functions, pf.functions]))
            traces.append((np.asarray(ps.trace, np.int64), np.asarray(pf.trace, np.int64)))
            mr_ids.append(mg.mr_id)
            source_ids.append(mg.source_id)
            ok_run = ps.error is None and pf.error is None
            verdict = None
            if mg.relation is not None and ok_run:
                so = ps.outputs[0] if len(ps.outputs) == 1 else ps.outputs
                fo = pf.outputs[0] if len(pf.outputs) == 1 else pf.outputs
                try:
                    verdict = bool(mg.relation(so, fo))
                except Exception:
                    ok_run = False
            evaluated.append(ok_run)
            passed.append(verdict)

        def stack(rows, width):
            return np.stack(rows) if rows else np.zeros((0, 2, width), np.int64)

        return {
            "lines": stack(rows_l, len(self.line_keys)),
            "branches": stack(rows_b, len(self.branch_keys)),
            "functions": stack(rows_f, len(self.func_keys)),
            "elements": stack(rows_l, len(self.line_keys)),  # legacy metrics
            "traces": traces,
            "mr_ids": np.asarray(mr_ids),
            "source_ids": np.asarray(source_ids),
            "mr_evaluated": np.asarray(evaluated, bool),
            "mr_passed": np.asarray(passed, dtype=object),
            "line_keys": self.line_keys,
            "branch_keys": self.branch_keys,
            "func_keys": self.func_keys,
        }
