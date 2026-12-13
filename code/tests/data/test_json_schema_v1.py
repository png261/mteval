"""The JSON Schemas in docs/schema/v1 accept a conforming package and reject the errors they are meant to catch."""
import json
from pathlib import Path

import pytest

from dataset_fixtures import make_v1_schema_package

jsonschema = pytest.importorskip("jsonschema")  # dev dependency (>= 4.18: Draft 2020-12)
SCHEMAS = Path(__file__).resolve().parents[2] / "docs" / "schema" / "v1"
FILES = ["subject_meta", "mr_spec", "pairs", "clean", "mutants_all", "expected_metrics"]


def _errors(name, data):
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    return list(jsonschema.Draft202012Validator(schema).iter_errors(data))


@pytest.fixture
def pkg(tmp_path):
    return make_v1_schema_package(tmp_path / "toy")


@pytest.mark.parametrize("name", FILES)
def test_conforming_package_matches_every_schema(pkg, name):
    assert _errors(name, json.loads((pkg / f"{name}.json").read_text())) == []


def test_single_mutant_record_matches_record_schema(pkg):
    mutants = json.loads((pkg / "mutants_all.json").read_text())
    assert _errors("mutant", mutants[0]) == []
    assert _errors("mutant", mutants)  # a list is not one record


def test_pairs_schema_rejects_old_input_encoding(pkg):
    pairs = json.loads((pkg / "pairs.json").read_text())
    pairs[0]["a"] = {"args": ["1"], "stdin": None}
    assert _errors("pairs", pairs)


def test_clean_schema_rejects_unknown_status_and_key(pkg):
    assert _errors("clean", {"0": {"status": "ok"}})
    assert _errors("clean", {"x": {"status": "pass"}})


def test_meta_schema_rejects_other_schema_version(pkg):
    meta = json.loads((pkg / "subject_meta.json").read_text())
    meta["schema_version"] = "mteval-v1.2-deep-telemetry"
    assert _errors("subject_meta", meta)


def test_mutant_schema_requires_outcome_lists(pkg):
    mutants = json.loads((pkg / "mutants_all.json").read_text())
    del mutants[0]["timedout"]
    assert _errors("mutants_all", mutants)
