"""`gatekeeper` command: CI adequacy gate."""

from typing import List
import typer
from mteval.gatekeeper.checker import check_adequacy_gate
from mteval.gatekeeper.sarif import generate_pr_comment_markdown
from mteval.cli._app import app
from mteval.cli._common import console


@app.command("gatekeeper")
def run_gatekeeper(
    stmt_cov: float = typer.Option(..., "--stmt", help="Measured Statement Coverage (0.0 to 1.0)"),
    diff_cov: float = typer.Option(..., "--diff", help="Measured Differential Coverage (0.0 to 1.0)"),
    noether_patterns: List[str] = typer.Option(..., "--noether", help="Covered Noether patterns (m_mono, m_conv, m_inv, m_adj, m_rev)"),
    min_stmt: float = typer.Option(0.85, "--min-stmt", help="Minimum statement coverage"),
    min_diff: float = typer.Option(0.70, "--min-diff", help="Minimum differential coverage"),
    min_noether: int = typer.Option(3, "--min-noether", help="Minimum number of distinct Noether patterns")
):
    """Check CI/CD Quality Gate acceptance criteria."""
    try:
        res = check_adequacy_gate(stmt_cov, diff_cov, noether_patterns,
                                  min_stmt=min_stmt, min_diff=min_diff, min_noether=min_noether)
    except ValueError as e:
        console.print(f"[bold red]{e}[/bold red]")
        raise typer.Exit(code=2)
    console.print(generate_pr_comment_markdown(res))
    if not res.passed:
        raise typer.Exit(code=1)
