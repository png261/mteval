import pytest

from mteval.provenance import Source, novel


def test_novel_has_no_citation():
    assert novel().fidelity == "novel"
    with pytest.raises(ValueError):
        Source(cite="Someone 2020", fidelity="novel")


def test_cited_item_needs_a_citation():
    with pytest.raises(ValueError):
        Source(cite="", fidelity="faithful")


def test_adapted_must_explain_the_difference():
    with pytest.raises(ValueError):
        Source(cite="A et al. 2020", fidelity="adapted")
    assert Source(cite="A et al. 2020", fidelity="adapted", note="uses tau-b").note


def test_rejects_unknown_labels():
    with pytest.raises(ValueError):
        Source(cite="A 2020", fidelity="sort-of")
    with pytest.raises(ValueError):
        Source(cite="A 2020", verified="trust-me")


def test_duplicate_metric_name_is_rejected():
    from mteval.metrics.base import BaseAdequacyMetric, register_metric

    @register_metric("__dup_probe__")
    class A(BaseAdequacyMetric):
        def compute(self, suite_indices, telemetry):
            return 0.0

    class B(A):
        pass

    with pytest.raises(ValueError):
        register_metric("__dup_probe__")(B)
    from mteval.metrics.base import METRIC_REGISTRY
    del METRIC_REGISTRY["__dup_probe__"]
