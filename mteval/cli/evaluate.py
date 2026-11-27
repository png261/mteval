"""`evaluate` command: score a test suite on a subject."""

import typer
from mteval.metrics.base import get_metric
from mteval.core.subject import Subject
from mteval.cli._app import app
from mteval.cli._common import console


@app.command("evaluate")
def evaluate_subject(
    subject: str = typer.Option(..., "--subject", "-s", help="Subject ID (e.g., pocketfft, sqlite, lapack)"),
    metric: str = typer.Option("C_diff", "--metric", "-m", help="Metric to evaluate"),
    suite_size: int = typer.Option(50, "--suite-size", "-k", help="Test suite size"),
    seed: int = typer.Option(0, "--seed", help="Seed for the random test suite")
):
    """Evaluate an adequacy metric on a benchmark subject."""
    import numpy as np
    try:
        subj = Subject(subject)
    except Exception as e:
        console.print(f"[bold red]Failed to load subject:[/bold red] {e}")
        raise typer.Exit(code=1)

    elem = subj.telemetry.get("elements")
    n_available = len(elem) if elem is not None else 100
    # random suite (the first k pairs would be biased by the pool order)
    indices = np.sort(np.random.default_rng(seed).choice(n_available, size=min(suite_size, n_available), replace=False))

    score = subj.evaluate_metric(metric, indices)
    console.print(f"[bold navy]Subject:[/bold navy] {subj.subject_id}")
    console.print(f"[bold cyan]Metric:[/bold cyan]  {metric} ({get_metric(metric).category})")
    console.print(f"[bold green]Score:[/bold green]   {score:.4f} ({score:.2%})  [dim](suite of {len(indices)}, seed {seed})[/dim]")
