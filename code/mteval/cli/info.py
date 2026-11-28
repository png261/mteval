"""`version` and `metrics` commands."""

from rich.table import Table
import mteval
from mteval.metrics.base import list_metrics, get_metric
from mteval.cli._app import app
from mteval.cli._common import console


@app.command()
def version():
    """Print framework version."""
    console.print(f"[bold green]MTEval Framework[/bold green] version [bold cyan]{mteval.__version__}[/bold cyan]")


@app.command("metrics")
def show_metrics():
    """List all registered Test Adequacy Criteria."""
    metrics = list_metrics()
    table = Table(title="[bold navy]Registered Adequacy Criteria[/bold navy]")
    table.add_column("Metric Identifier", style="bold green")
    table.add_column("Category", style="cyan")
    table.add_column("Class", style="white")
    table.add_column("Source", style="magenta")
    table.add_column("Fidelity", style="yellow")

    for m in metrics:
        inst = get_metric(m)
        src = inst.source
        table.add_row(m, inst.category, inst.__class__.__name__,
                      src.short() if src else "-", src.fidelity if src else "-")
    console.print(table)
