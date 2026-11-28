"""Every metric and meta-metric follows the same template and lives in its own module."""

import importlib.util
from pathlib import Path

import pytest

from mteval.meta_metrics import META_METRICS
from mteval.metrics import METRIC_REGISTRY
from mteval.provenance import Source

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", sorted(METRIC_REGISTRY))
def test_metric_follows_the_template(name):
    cls = METRIC_REGISTRY[name]
    assert METRIC_REGISTRY[cls.name] is cls  # aliases (C_line/C_stmt) share one class
    assert cls.category not in ("", "base", "custom")
    assert (cls.__doc__ or "").strip(), f"{name} needs a docstring"
    assert cls.__module__.startswith("mteval.metrics."), cls.__module__
    assert isinstance(cls.source, Source), f"{name} must declare where it comes from (source=Source(...) or novel())"


@pytest.mark.parametrize("name", sorted(META_METRICS))
def test_meta_metric_follows_the_template(name):
    mm = META_METRICS[name]
    assert mm.description and mm.group
    assert isinstance(mm.source, Source), f"{name} must declare where it comes from (source=Source(...) or novel())"
    assert mm.func.__module__ == f"mteval.meta_metrics.{mm.group}.{mm.func.__module__.rsplit('.', 1)[-1]}"


def test_every_public_module_is_registered():
    """A module under metrics/<group>/ or meta_metrics/<group>/ that is not imported by its group package would be dead code."""
    import mteval.meta_metrics as mmpkg
    import mteval.metrics as mpkg

    for pkg, base in ((mpkg, "mteval.metrics"), (mmpkg, "mteval.meta_metrics")):
        for group_dir in sorted(Path(pkg.__file__).parent.iterdir()):
            if not group_dir.is_dir() or group_dir.name.startswith(("_", ".")):
                continue
            importlib.import_module(f"{base}.{group_dir.name}")
            for f in sorted(group_dir.glob("[a-z]*.py")):
                if f.stem != "__init__":
                    assert f"{base}.{group_dir.name}.{f.stem}" in __import__("sys").modules, f


def test_registry_reference_is_up_to_date():
    spec = importlib.util.spec_from_file_location("gen", ROOT / "tools" / "docs" / "generate_registry_reference.py")
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    assert gen.OUT.read_text() == gen.render(), "run: python tools/docs/generate_registry_reference.py"
