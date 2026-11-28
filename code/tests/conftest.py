"""Shared pytest configuration."""

import pytest

import mteval.metrics._common as metrics_common


@pytest.fixture(autouse=True)
def _fresh_metric_warnings():
    """Metrics warn once per process about missing telemetry; reset so tests do not depend on order."""
    metrics_common._warned.clear()
