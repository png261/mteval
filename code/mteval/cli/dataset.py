"""`mteval dataset ...` commands: list, download, verify, validate, audit, push."""

import os
from pathlib import Path
from typing import Optional
import typer
from rich.table import Table
from mteval.data_loader.cache import get_cache_dir, is_subject_cached
from mteval.data_loader.catalog import Catalog
from mteval.data_loader.zenodo import ZenodoClient, DEFAULT_ZENODO_RECORD
from mteval.data_loader.integrity import verify_manifest
from mteval.cli._app import dataset_app
from mteval.cli._common import console, resolve_target


@dataset_app.command("list")
def list_subjects(
    tier: Optional[str] = typer.Option(None, "--tier", "-t", help="Filter by scale tier (large, medium, small, scientific)"),
    domain: Optional[str] = typer.Option(None, "--domain", "-d", help="Filter by domain (dbms, solvers, compilers, fft, algorithmic...)")
):
    """List all benchmark subjects from catalog with cache status."""
    cat = Catalog.load()
    subjects = cat.filter_subjects(tier=tier, domain=domain) if (tier or domain) else [
        dict(meta, id=sid) for sid, meta in cat.subjects.items()
    ]

    table = Table(title="[bold navy]MTEval Benchmark Subjects Catalog[/bold navy]")
    table.add_column("Subject ID", style="bold green")
    table.add_column("Tier", style="magenta")
    table.add_column("Domain", style="cyan")
    table.add_column("LOC", style="white", justify="right")
    table.add_column("Mutants", style="yellow", justify="right")
    table.add_column("Real Bugs", style="red", justify="right")
    table.add_column("Status", style="bold")

    for s in subjects:
        sid = s["id"]
        cached = is_subject_cached(sid)
        if cached:
            status_str = "[green]Cached [✓][/green]"
        elif s.get("availability", "v1-preview") != "v1-preview":
            status_str = f"[dim]{s['availability'].capitalize()} (not released)[/dim]"
        else:
            status_str = "[dim]Remote [-][/dim]"
        table.add_row(
            sid,
            s.get("tier", "unknown"),
            s.get("domain", "unknown"),
            f"{s['loc']:,}" if "loc" in s else "–",  # unreleased entries carry no counts
            str(s.get("num_mutants", "–")),
            str(s.get("num_real_defects", "–")),
            status_str
        )

    console.print(table)
    console.print(f"[dim]Total subjects listed: {len(subjects)} | Cache dir: {get_cache_dir()}[/dim]")


@dataset_app.command("download")
def download_dataset(
    subject: Optional[str] = typer.Argument(None, help="Specific subject ID to download (e.g., sqlite, duckdb, pocketfft)"),
    tier: Optional[str] = typer.Option(None, "--tier", "-t", help="Download all subjects in scale tier (large, medium, small, scientific)"),
    domain: Optional[str] = typer.Option(None, "--domain", "-d", help="Download all subjects in domain (dbms, solvers, compilers, etc.)"),
    all_subjects: bool = typer.Option(False, "--all", "-a", help="Download all benchmark subjects"),
    force: bool = typer.Option(False, "--force", "-f", help="Force re-download even if already cached"),
    record_id: str = typer.Option(DEFAULT_ZENODO_RECORD, "--record-id", "-r", help="Zenodo record ID"),
    token: Optional[str] = typer.Option(None, "--token", envvar="ZENODO_TOKEN", help="Zenodo Personal Access Token (prefer the ZENODO_TOKEN environment variable)"),
    sandbox: bool = typer.Option(False, "--sandbox", help="Use Zenodo Sandbox environment")
):
    """Download atomic subject packages or groups from Zenodo."""
    client = ZenodoClient(token=token, use_sandbox=sandbox)
    try:
        if subject:
            console.print(f"[*] Downloading atomic package for subject '[bold cyan]{subject}[/bold cyan]'...")
            dest = client.download_subject(subject, record_id=record_id, force=force)
            console.print(f"[bold green][✓] Download complete:[/bold green] {dest}")
        elif tier or domain or all_subjects:
            filter_desc = f"tier={tier}" if tier else (f"domain={domain}" if domain else "ALL")
            console.print(f"[*] Downloading subject group ({filter_desc})...")
            paths = client.download_filtered(tier=tier, domain=domain, all_subjects=all_subjects, record_id=record_id, force=force)
            console.print(f"[bold green][✓] Downloaded {len(paths)} subjects successfully.[/bold green]")
        else:
            # Default prompt
            console.print("[yellow]Please specify a subject (e.g. `mteval dataset download sqlite`), --tier, --domain, or --all.[/yellow]")
            console.print("[dim]Run `mteval dataset list` to browse available subjects.[/dim]")
    except Exception as e:
        console.print(f"[bold red][✗] Download failed:[/bold red] {e}")
        raise typer.Exit(code=1)


@dataset_app.command("verify")
def verify_subject_manifest(subject: str = typer.Argument(..., help="Subject ID to verify")):
    """Verify integrity of a cached subject against its MANIFEST.sha256."""
    s_dir = resolve_target(subject)
    if s_dir is None:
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


@dataset_app.command("validate")
def validate_subject_cli(
    target: str = typer.Argument(..., help="Subject ID or local subject directory path to validate"),
    verify_hashes: bool = typer.Option(False, "--verify-hashes", help="Also hash every file listed in MANIFEST.sha256"),
    skip_expected: bool = typer.Option(False, "--skip-expected", help="Do not recompute expected_metrics.json (schema v1 packages)"),
):
    """Validate a subject's package layout; mteval-package/1 packages also get the strict schema checks."""
    from mteval.dataset.template import validate_subject_dataset
    
    target_path = resolve_target(target)
    if target_path is None:
        console.print(f"[bold red]Subject '{target}' not found locally or in cache.[/bold red]")
        raise typer.Exit(code=1)

    console.print(f"[*] Validating '{target_path.name}' against MTEval Common Template...")
    is_valid, errors = validate_subject_dataset(target_path, verify_hashes=verify_hashes, check_expected=not skip_expected)
    if is_valid:
        console.print(f"[bold green][✓] Subject '{target_path.name}' has the required MTEval package layout.[/bold green]")
    else:
        console.print(f"[bold red][✗] Validation FAILED for '{target_path.name}':[/bold red]")
        for err in errors:
            console.print(f"  [red]- {err}[/red]")
        raise typer.Exit(code=1)


@dataset_app.command("audit")
def audit_subject_cli(
    target: str = typer.Argument(..., help="Subject ID or local subject directory path to audit"),
    skip_exec: bool = typer.Option(False, "--skip-exec", help="Skip loading the subject and evaluating sample metrics"),
    skip_hashes: bool = typer.Option(False, "--skip-hashes", help="Do not hash every file against MANIFEST.sha256"),
    json_out: Optional[str] = typer.Option(None, "--json", help="Also write the full report to this JSON file"),
):
    """Audit a dataset: hard errors (integrity, structure) and measured ground-truth warnings."""
    import json
    from mteval.dataset.quality import audit_dataset

    target_path = resolve_target(target)
    if target_path is None:
        console.print(f"[bold red]Subject '{target}' not found locally or in cache.[/bold red]")
        raise typer.Exit(code=1)

    console.print(f"[*] Auditing [bold cyan]{target_path.resolve()}[/bold cyan] ...")
    report = audit_dataset(target_path, live_exec_test=not skip_exec, verify_hashes=not skip_hashes)

    colors = {"error": "bold red", "warn": "yellow", "info": "dim"}
    table = Table(title=f"[bold]Dataset audit: {report.subject_id}[/bold]")
    table.add_column("ID", style="cyan", width=5)
    table.add_column("Level", width=7)
    table.add_column("Check", style="white", min_width=22)
    table.add_column("Finding", style="dim")
    for f in report.findings:
        table.add_row(f.check_id, f"[{colors[f.level]}]{f.level.upper()}[/{colors[f.level]}]", f.title, f.message)
    if report.findings:
        console.print(table)

    mt = Table(title="Measured properties")
    mt.add_column("Metric", style="cyan")
    mt.add_column("Value")
    for k, v in report.metrics.items():
        mt.add_row(k, str(v))
    console.print(mt)

    if json_out:
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump(report.to_dict(), fh, indent=2, default=str)
        console.print(f"[dim]Report written to {json_out}[/dim]")

    console.print(f"\n[bold]{len(report.errors)} error(s), {len(report.warnings)} warning(s)[/bold] in {report.duration_s:.2f}s.")
    if report.passed:
        note = " Review the warnings before using the kill matrix as ground truth." if report.warnings else ""
        console.print(f"[bold green]No hard errors.[/bold green]{note}\n")
    else:
        console.print("[bold red]Hard errors found: the dataset must not be used until they are fixed.[/bold red]\n")
        raise typer.Exit(code=1)


@dataset_app.command("push-zenodo")
def push_zenodo_cli(
    file: Optional[str] = typer.Option(None, "--file", "-f", help="Specific tarball file to upload (.tar.gz)"),
    all_packages: bool = typer.Option(False, "--all", "-a", help="Upload all packages in dist/packages/"),
    sandbox: bool = typer.Option(False, "--sandbox", help="Upload to Zenodo Sandbox"),
    token: Optional[str] = typer.Option(None, "--token", envvar="ZENODO_TOKEN", help="Zenodo Personal Access Token (prefer the ZENODO_TOKEN environment variable)"),
    record_id: Optional[str] = typer.Option(None, "--record-id", "-r", help="Existing deposition ID to upload into"),
    publish: bool = typer.Option(False, "--publish", help="Publish immediately (irreversible)")
):
    """Upload certified benchmark dataset tarball(s) to Zenodo."""
    from mteval.dataset.zenodo_uploader import ZenodoUploader
    tok = token or os.environ.get("ZENODO_TOKEN")
    if not tok:
        console.print("[bold red][✗] ZENODO_TOKEN not found![/bold red]")
        console.print("Please set your Zenodo Personal Access Token with:")
        console.print("  [bold cyan]export ZENODO_TOKEN=\"your_token_here\"[/bold cyan]")
        console.print("Or pass it via: [cyan]--token <your_token>[/cyan]\n")
        url = "https://sandbox.zenodo.org/account/settings/applications/tokens/new/" if sandbox else "https://zenodo.org/account/settings/applications/tokens/new/"
        console.print(f"Generate a token in 30s at: [underline blue]{url}[/underline blue]")
        raise typer.Exit(code=1)

    uploader = ZenodoUploader(token=tok, use_sandbox=sandbox)
    files_to_upload = []
    if file:
        p = Path(file)
        if not p.exists():
            console.print(f"[bold red]File not found: {p}[/bold red]")
            raise typer.Exit(code=1)
        files_to_upload.append(p)
    elif all_packages:
        dist_dir = Path("dist/packages")
        if dist_dir.exists():
            files_to_upload.extend(list(dist_dir.glob("*.tar.gz")))
    else:
        default_pkg = Path("mteval_test_dataset.tar.gz")
        if default_pkg.exists():
            files_to_upload.append(default_pkg)
        dist_dir = Path("dist/packages")
        if dist_dir.exists():
            for pkg in dist_dir.glob("*.tar.gz"):
                if pkg not in files_to_upload:
                    files_to_upload.append(pkg)

    if not files_to_upload:
        console.print("[bold red]No .tar.gz dataset packages found to upload.[/bold red]")
        raise typer.Exit(code=1)

    try:
        uploader.deposit_packages(files=files_to_upload, deposition_id=record_id, publish=publish)
    except Exception as e:
        console.print(f"[bold red][✗] Zenodo upload failed:[/bold red] {e}")
        raise typer.Exit(code=1)
