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
