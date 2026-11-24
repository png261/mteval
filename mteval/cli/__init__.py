"""MTEval command line interface (Typer + Rich); one module per command group."""

from mteval.cli._app import app
from mteval.cli import info, dataset, evaluate, gatekeeper  # noqa: F401  (register the commands)

__all__ = ["app"]
