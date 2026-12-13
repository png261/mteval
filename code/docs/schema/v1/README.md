# JSON Schemas of package schema `mteval-package/1`

Machine-readable form of [`PACKAGE_SCHEMA_v1.md`](../../PACKAGE_SCHEMA_v1.md) (JSON Schema 2020-12), one file per JSON file
of a package. They check the shape of each file on its own, so tools outside Python can use them:

```bash
pip install check-jsonschema
check-jsonschema --schemafile docs/schema/v1/pairs.schema.json mteval_tcas_v1/pairs.json
```

Rules that relate files to each other (pair ids 0..n-1, MR ids that match `mr_spec.json`, kills on valid pairs only,
`counts` and `population.json` equal to the data, `expected_metrics.json` recomputed) are not expressible here.
`mteval dataset validate` checks those, and repeats the type rules of these schemas that it relies on (Input
encoding, statuses, required numeric fields), without needing a JSON Schema library.

| File | Schema |
|:--|:--|
| `subject_meta.json` | `subject_meta.schema.json` |
| `mr_spec.json` | `mr_spec.schema.json` |
| `pairs.json` | `pairs.schema.json` |
| `clean.json` | `clean.schema.json` |
| `mutants_all.json` (list) | `mutants_all.schema.json` |
| `mutants/m<k>.json` (one record) | `mutant.schema.json` |
| `expected_metrics.json` | `expected_metrics.schema.json` |

Checked against the published tcas and tot_info packages and the test fixture (`tests/data/test_json_schema_v1.py`).
