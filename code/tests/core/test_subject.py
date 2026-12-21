import json
import numpy as np
import pytest
from mteval.metrics import get_metric
from dataset_fixtures import write_dataset


def test_subject_reads_pairs_jsonl_so_mr_ids_exist(tmp_path):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    write_dataset(tmp_path / "telemetry")
    (tmp_path / "pairs.jsonl").write_text("\n".join(json.dumps({"id": i, "mr": f"mr{i % 2}"}) for i in range(3)))
    tel = Subject(str(tmp_path)).telemetry
    assert tel["mr_ids"].tolist() == ["mr0", "mr1", "mr0"]
    assert get_metric("A_kMR1_branch").compute(np.array([0, 1, 2]), tel) > 0


def test_corrupt_subject_json_warns(tmp_path):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    (tmp_path / "mutants.json").write_text("{not json")
    with pytest.warns(RuntimeWarning, match="mutants.json"):
        Subject(str(tmp_path))


def _subject_with(tmp_path, mutants, pairs):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    write_dataset(tmp_path / "telemetry")
    (tmp_path / "pairs.jsonl").write_text("\n".join(json.dumps(p) for p in pairs))
    (tmp_path / "mutants.json").write_text(json.dumps(mutants))
    return Subject(str(tmp_path))


def test_build_failed_and_equivalent_mutants_are_invalid(tmp_path):
    mutants = [{"id": i, "status": s, "kills": [0]} for i, s in
               enumerate(["ok", "build_fail", "tce_equivalent", "hang_or_crash", "nocompile"])]
    tel = _subject_with(tmp_path, mutants, [{"id": i, "mr": "m"} for i in range(3)]).telemetry
    assert tel["mutant_valid"].tolist() == [True, False, False, True, False]


def test_minimal_mask_is_derived_from_the_kill_matrix_when_no_subsumption_file(tmp_path):
    # kill sets {0,1}, {0}, {0}, {1,2}, {} -> minimal representatives: the first {0} and {1,2}
    mutants = [{"id": 0, "kills": [0, 1]}, {"id": 1, "kills": [0]}, {"id": 2, "kills": [0]},
               {"id": 3, "kills": [1, 2]}, {"id": 4, "kills": []}]
    sub = _subject_with(tmp_path, mutants, [{"id": i, "mr": "m"} for i in range(3)])
    assert sub.telemetry["minimal_mask"].tolist() == [False, True, False, True, False]
    assert get_metric("MS_mt_min").compute(np.array([0]), sub.telemetry) == pytest.approx(0.5)


def test_source_ids_are_read_from_pairs_so_k_mr_can_exceed_one(tmp_path):
    pairs = [{"id": i, "mr": "m", "src_test": i // 2} for i in range(3)]
    tel = _subject_with(tmp_path, [{"id": 0, "kills": []}], pairs).telemetry
    assert tel["source_ids"].tolist() == ["0", "0", "1"]


def test_crash_dominated_mutants_are_flagged(tmp_path):
    mutants = [{"id": 0, "kills": [0], "crashes": [0, 1, 2]}, {"id": 1, "kills": [0], "crashes": []}]
    with pytest.warns(RuntimeWarning, match="crash"):
        tel = _subject_with(tmp_path, mutants, [{"id": i, "mr": "m"} for i in range(3)]).telemetry
    assert tel["mutant_crash_dominated"].tolist() == [True, False]


def test_missing_mutation_data_is_nan_not_zero(tmp_path):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    write_dataset(tmp_path / "telemetry")
    tel = Subject(str(tmp_path)).telemetry
    for name in ("MS_mt", "MS_mt_rel", "MS_mt_min", "MR_FDR", "FDR_pair"):
        assert np.isnan(get_metric(name).compute(np.array([0, 1]), tel)), name


def test_timedout_key_counts_as_crash_and_strict_kill_view_excludes_crash_cells(tmp_path):
    mutants = [{"id": 0, "kills": [0, 1], "crashes": [1], "timedout": [2], "reached": 1},
               {"id": 1, "kills": [], "reached": 0}]
    tel = _subject_with(tmp_path, mutants, [{"id": i, "mr": "m"} for i in range(3)]).telemetry
    assert tel["crash_matrix"][0].tolist() == [False, True, True]            # 'timedout' was ignored before
    assert tel["kill_matrix_strict"][0].tolist() == [True, False, False]     # pair 1 is kill AND crash
    assert tel["mutant_reached"].tolist() == [True, False]


def test_z3_sae_kills_are_left_out_of_the_ground_truth(tmp_path):
    """Z3 only: SAE pairs score the measures, but their kills count neither in MS* nor in the minimal set."""
    mutants = [{"id": 0, "kills": [0], "reached": 1}, {"id": 1, "kills": [1], "reached": 1}]
    pairs = [{"id": 0, "mr": "fusion_sat"}, {"id": 1, "mr": "sae"}, {"id": 2, "mr": "sae"}]
    for name, expected in (("z3", 1.0), ("other", 0.5)):
        (tmp_path / name).mkdir()
        tel = _subject_with(tmp_path / name, mutants, pairs).telemetry
        for gt in ("MS_mt_rel_strict", "MS_mt_min"):
            assert get_metric(gt).compute(np.array([0]), tel) == expected, (name, gt)
        assert get_metric("MS_mt_rel_strict").compute(np.array([1]), tel) == (0.0 if name == "z3" else 0.5)
        assert tel["kill_matrix_strict"][1].tolist() == [False, True, False]   # the raw view keeps them


def test_cell_status_gives_the_same_matrices_as_the_lists(tmp_path):
    """Crash and strict kill matrices built from cell_status equal those built from the lists."""
    lists = [{"id": 0, "kills": [0, 1], "crashes": [1], "timedout": [2], "reached": 1},
             {"id": 1, "kills": [2], "crashes": [], "reached": 1}]
    with_status = [dict(lists[0], cell_status={"0": "violated", "1": "output_cap", "2": "timeout"}),
                   dict(lists[1], cell_status={"2": "violated"})]
    pairs = [{"id": i, "mr": "m"} for i in range(3)]
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    a = _subject_with(tmp_path / "a", lists, pairs).telemetry
    b = _subject_with(tmp_path / "b", with_status, pairs).telemetry
    for key in ("kill_matrix", "crash_matrix", "kill_matrix_strict"):
        assert np.array_equal(a[key], b[key]), key
    assert a["cell_status"][0].tolist() == [1, 2, 3]   # violated, crash, timeout (lists cannot say output_cap)
    assert b["cell_status"][0].tolist() == [1, 4, 3]
