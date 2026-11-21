"""
MTEval Command Line Interface.
Supports Typer + Rich when installed, with standard argparse fallback.
"""

import sys
from pathlib import Path
from typing import Optional, List

import mteval
from mteval.metrics.base import list_metrics, get_metric
from mteval.data_loader.cache import list_cached_subjects, get_cache_dir, get_subject_dir
from mteval.data_loader.zenodo import ZenodoClient, DEFAULT_ZENODO_RECORD
from mteval.data_loader.integrity import verify_manifest
from mteval.core.subject import Subject
from mteval.gatekeeper.checker import check_adequacy_gate
from mteval.gatekeeper.sarif import generate_pr_comment_markdown
from mteval.meta_analysis.reporter import print_meta_analysis_table

try:
    import typer
    from rich.console import Console
    from rich.table import Table
    HAS_TYPER = True
except ImportError:
    HAS_TYPER = False

if HAS_TYPER:
    app = typer.Typer(
        name="mteval",
        help="MTEval: Benchmark & Evaluation Framework for Metamorphic Testing Adequacy Criteria.",
        add_completion=False
    )
    dataset_app = typer.Typer(help="Manage and download Zenodo benchmark datasets.")
    app.add_typer(dataset_app, name="dataset")
    console = Console()

    @app.command()
    def version():
        """Print framework version."""
        console.print(f"[bold green]MTEval Framework[/bold green] version [bold cyan]{mteval.__version__}[/bold cyan]")

    @dataset_app.command("download")
    def download_dataset(
        record_id: str = typer.Option(DEFAULT_ZENODO_RECORD, "--record-id", "-r", help="Zenodo Record ID or DOI"),
        token: Optional[str] = typer.Option(None, "--token", "-t", help="Zenodo Personal Access Token"),
        sandbox: bool = typer.Option(False, "--sandbox", help="Use Zenodo Sandbox environment")
    ):
        """Download and unpack benchmark dataset from Zenodo."""
        console.print(f"[*] Connecting to Zenodo ({'SANDBOX' if sandbox else 'PRODUCTION'})...")
        client = ZenodoClient(token=token, use_sandbox=sandbox)
        try:
            dest = client.download_dataset(record_id=record_id)
            console.print(f"[bold green][✓] Dataset successfully downloaded & extracted to:[/bold green] {dest}")
        except Exception as e:
            console.print(f"[bold red][✗] Download failed:[/bold red] {e}")
            raise typer.Exit(code=1)

    @dataset_app.command("list")
    def list_local_subjects():
        """List all subjects currently available in local cache."""
        subjects = list_cached_subjects()
        table = Table(title="[bold navy]Cached Benchmark Subjects[/bold navy]")
        table.add_column("Subject ID", style="bold green")
        table.add_column("Cache Location", style="cyan")

        if not subjects:
            console.print("[yellow]No subjects cached yet. Run `mteval dataset download` to fetch datasets.[/yellow]")
            return

        for s in subjects:
            table.add_row(s, str(get_subject_dir(s)))
        console.print(table)

    @dataset_app.command("verify")
    def verify_subject_manifest(subject: str = typer.Argument(..., help="Subject ID to verify")):
        """Verify integrity of a cached subject against its MANIFEST.sha256."""
        s_dir = get_subject_dir(subject)
        if not s_dir.exists():
            console.print(f"[bold red]Subject '{subject}' not found in cache.[/bold red]")
            raise typer.Exit(code=1)
        
        is_valid, errors = verify_manifest(s_dir)
        if is_valid:
            console.print(f"[bold green][✓] Integrity check PASSED for '{subject}' (All hashes match).[/bold green]")
        else:
            console.print(f"[bold red][✗] Integrity check FAILED for '{subject}':[/bold red]")
            for f, err in errors.items():
                console.print(f"  - {f}: {err}")
            raise typer.Exit(code=1)

    @app.command("metrics")
    def show_metrics():
        """List all registered Test Adequacy Criteria."""
        metrics = list_metrics()
        table = Table(title="[bold navy]Registered Adequacy Criteria[/bold navy]")
        table.add_column("Metric Identifier", style="bold green")
        table.add_column("Category", style="cyan")
        table.add_column("Class", style="white")

        for m in metrics:
            inst = get_metric(m)
            table.add_row(m, inst.category, inst.__class__.__name__)
        console.print(table)

    @app.command("evaluate")
    def evaluate_subject(
        subject: str = typer.Option(..., "--subject", "-s", help="Subject ID (e.g., pocketfft, lapack)"),
        metric: str = typer.Option("C_diff", "--metric", "-m", help="Metric to evaluate"),
        suite_size: int = typer.Option(50, "--suite-size", "-k", help="Test suite size")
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
        indices = np.arange(min(suite_size, n_available))

        score = subj.evaluate_metric(metric, indices)
        console.print(f"[bold navy]Subject:[/bold navy] {subj.subject_id}")
        console.print(f"[bold cyan]Metric:[/bold cyan]  {metric} ({get_metric(metric).category})")
        console.print(f"[bold green]Score:[/bold green]   {score:.4f} ({score:.2%})")

    @app.command("gatekeeper")
    def run_gatekeeper(
        stmt_cov: float = typer.Option(..., "--stmt", help="Measured Statement Coverage (0.0 to 1.0)"),
        diff_cov: float = typer.Option(..., "--diff", help="Measured Differential Coverage (0.0 to 1.0)"),
        noether_patterns: List[str] = typer.Option(..., "--noether", help="Covered Noether patterns (m_mono, m_conv, etc.)")
    ):
        """Check CI/CD Quality Gate acceptance criteria."""
        res = check_adequacy_gate(stmt_cov, diff_cov, noether_patterns)
        console.print(generate_pr_comment_markdown(res))
        if not res.passed:
            raise typer.Exit(code=1)

else:
    # Standard argparse fallback
    import argparse

    def app():
        parser = argparse.ArgumentParser(prog="mteval", description="MTEval Framework")
        subparsers = parser.add_subparsers(dest="command")

        # version
        subparsers.add_parser("version", help="Print framework version")

        # metrics
        subparsers.add_parser("metrics", help="List registered adequacy criteria")

        # evaluate
        eval_parser = subparsers.add_parser("evaluate", help="Evaluate adequacy metric")
        eval_parser.add_argument("--subject", "-s", required=True, help="Subject ID")
        eval_parser.add_argument("--metric", "-m", default="C_diff", help="Metric to evaluate")
        eval_parser.add_argument("--suite-size", "-k", type=int, default=50, help="Test suite size")

        args = parser.parse_args()
        if args.command == "version":
            print(f"MTEval Framework version {mteval.__version__}")
        elif args.command == "metrics":
            print("Registered Adequacy Criteria:")
            for m in list_metrics():
                print(f" - {m}")
        elif args.command == "evaluate":
            import numpy as np
            subj = Subject(args.subject)
            elem = subj.telemetry.get("elements")
            n = len(elem) if elem is not None else 100
            score = subj.evaluate_metric(args.metric, np.arange(min(args.suite_size, n)))
            print(f"Subject: {subj.subject_id} | Metric: {args.metric} | Score: {score:.4f} ({score:.2%})")
        else:
            parser.print_help()

if __name__ == "__main__":
    app()
