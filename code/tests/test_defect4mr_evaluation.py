import importlib.util
import json
from pathlib import Path


SPEC = importlib.util.spec_from_file_location("d4mr", Path(__file__).resolve().parents[1] / "experiments" / "run_defect4mr_evaluation.py")
d4mr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(d4mr)


def _row(case, mutant, mr, group, verdict, why):
    return {"case": case, "mutant_id": mutant, "mr_id": mr, "group": group, "verdict": verdict, "why": why}


def test_load_matrices_builds_kill_crash_and_validity(tmp_path):
    rows = [
        _row("X-A-001", "m0", "T1", "T1", "kill", "oracle_violated"),
        _row("X-A-001", "m0", "B1-1", "B1", "survive", "pass"),
        _row("X-A-001", "m1", "T1", "T1", "kill", "crash_rc-11"),
        _row("X-A-001", "m1", "B1-1", "B1", "survive", "pass"),
        _row("X-A-001", "m2", None, None, "nocompile", None),
    ]
    p = tmp_path / "results.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    tele, suites = d4mr.load_matrices(p)["x-a-001"]
    assert tele["mr_ids"].tolist() == ["B1-1", "T1"]
    assert tele["kill_matrix"].tolist() == [[False, True], [False, False], [False, False]]
    assert tele["crash_matrix"].tolist() == [[False, False], [False, True], [False, False]]
    assert tele["mutant_valid"].tolist() == [True, True, False]
    assert suites["T1"].tolist() == [1] and suites["B1"].tolist() == [0]


def test_real_defect_face_parsing(tmp_path):
    md = tmp_path / "face.md"
    md.write_text("| case_id | T1 | B1 | B2 | A1-a | A1-b | m | s |\n|---|---|---|---|---|---|---|---|\n"
                  "| a-blis-001 | DETECT | 1/3 | 0/3 | RETAIN | LOSE | x | y |\n")
    assert d4mr.load_real_defect_face(md) == {"a-blis-001": {"T1": 1.0, "B1": 1 / 3, "B2": 0.0, "A1": 0.5}}


def test_load_package_reads_mutants_and_real_bug_labels(tmp_path):
    case = tmp_path / "a-x-001"
    (case / "mutants").mkdir(parents=True)
    pairs = [{"pair_id": p, "mr_id": p, "group": p.split("-")[0]} for p in ("A1-a", "B1-1", "T1")]
    (case / "pairs.json").write_text(json.dumps({"pairs": pairs}))
    (case / "realbugs.json").write_text(json.dumps({"subject_id": "A-X-001", "real_bug_count": 1,
                                                     "reproduced_by_mr": {"A1-a": 1, "B1-1": 0, "T1": 1}}))
    for i, killed in enumerate([["T1"], ["T1", "B1-1"], []]):
        (case / "mutants" / f"m{i}.json").write_text(json.dumps({"mutant_id": f"m{i}", "killed_by_pairs": killed}))
    (case / "mutants" / "manifest.json").write_text(json.dumps({"mutants": []}))   # index file, not a mutant
    (case / "mutants" / "._m0.json").write_bytes(b"\x00\x05\x16\x07")              # AppleDouble debris
    skipped = tmp_path / "b-y-001"                                                  # unverified case: no mutants, no labels
    skipped.mkdir()
    (skipped / "realbugs.json").write_text(json.dumps({"subject_id": "B-Y-001", "real_bug_count": 1}))
    mats, face = d4mr.load_package(tmp_path)
    assert list(mats) == ["a-x-001"]
    tele, suites = mats["a-x-001"]
    assert tele["mr_ids"].tolist() == ["A1-a", "B1-1", "T1"]
    assert tele["kill_matrix"].tolist() == [[False, False, True], [False, True, True], [False, False, False]]
    assert suites["T1"].tolist() == [2] and suites["B2"].tolist() == []
    assert face["a-x-001"] == {"T1": 1.0, "B1": 0.0, "A1": 1.0}
