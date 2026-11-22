"""
MTEval Command Line Interface.
Supports Typer + Rich when installed, with standard argparse fallback.
"""

import os
import sys
from pathlib import Path
from typing import Optional, List

import mteval
from mteval.metrics.base import list_metrics, get_metric
from mteval.data_loader.cache import list_cached_subjects, get_cache_dir, get_subject_dir, is_subject_cached
from mteval.data_loader.catalog import Catalog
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
    dataset_app = typer.Typer(help="Manage, explore, and download Zenodo benchmark datasets.")
    app.add_typer(dataset_app, name="dataset")
    console = Console()

    @app.command()
    def version():
        """Print framework version."""
        console.print(f"[bold green]MTEval Framework[/bold green] version [bold cyan]{mteval.__version__}[/bold cyan]")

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
            status_str = "[green]Cached [✓][/green]" if cached else "[dim]Remote [-][/dim]"
            table.add_row(
                sid,
                s.get("tier", "unknown"),
                s.get("domain", "unknown"),
                f"{s.get('loc', 0):,}",
                str(s.get("num_mutants", 0)),
                str(s.get("num_real_defects", 0)),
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
        record_id: str = typer.Option(DEFAULT_ZENODO_RECORD, "--record-id", "-r", help="Zenodo Record ID or DOI"),
        token: Optional[str] = typer.Option(None, "--token", help="Zenodo Personal Access Token"),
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

    @dataset_app.command("validate")
    def validate_subject_cli(
        target: str = typer.Argument(..., help="Subject ID or local subject directory path to validate")
    ):
        """Validate a subject against the MTEval Common Dataset Template (Schema v1.2)."""
        from mteval.data_loader.template import validate_subject_dataset
        
        target_path = Path(target)
        if not target_path.exists():
            target_path = get_subject_dir(target)
        
        if not target_path.exists():
            console.print(f"[bold red]Subject '{target}' not found locally or in cache.[/bold red]")
            raise typer.Exit(code=1)

        console.print(f"[*] Validating '{target_path.name}' against MTEval Common Template...")
        is_valid, errors = validate_subject_dataset(target_path)
        if is_valid:
            console.print(f"[bold green][✓] Subject '{target_path.name}' fully conforms to MTEval Common Template (Schema v1.2 Deep-Telemetry).[/bold green]")
        else:
            console.print(f"[bold red][✗] Validation FAILED for '{target_path.name}':[/bold red]")
            for err in errors:
                console.print(f"  [red]- {err}[/red]")
            raise typer.Exit(code=1)

    @dataset_app.command("audit")
    def audit_subject_cli(
        target: str = typer.Argument(..., help="Subject ID or local subject directory path to audit"),
        skip_exec: bool = typer.Option(False, "--skip-exec", help="Skip live execution test")
    ):
        """Run the comprehensive 5-Pillar Quality Certification Suite on a dataset."""
        from mteval.data_loader.quality import audit_dataset
        
        target_path = Path(target)
        if not target_path.exists():
            target_path = get_subject_dir(target)
        
        if not target_path.exists():
            console.print(f"[bold red]Subject '{target}' not found locally or in cache.[/bold red]")
            raise typer.Exit(code=1)

        console.print(f"\n[bold navy]======================================================================[/bold navy]")
        console.print(f"[bold navy]MTEVAL DATASET QUALITY CERTIFICATION GATEWAY[/bold navy]")
        console.print(f"[bold navy]======================================================================[/bold navy]")
        console.print(f"[*] Target subject : [bold cyan]{target_path.resolve()}[/bold cyan]")
        console.print(f"[*] Running 5-Pillar Rigorous Verification...\n")

        report = audit_dataset(target_path, live_exec_test=not skip_exec)

        table = Table(title=f"[bold]Quality Audit Results: {report.subject_id}[/bold]")
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Pillar & Check Name", style="white", min_width=30)
        table.add_column("Status", width=10, justify="center")
        table.add_column("Audit Findings & Details", style="dim")

        for r in report.results:
            status_str = "[bold green]PASS[/bold green]" if r.passed else "[bold red]FAIL[/bold red]"
            table.add_row(r.check_id, r.name, status_str, r.details)

        console.print(table)

        console.print(f"\n[bold]Summary:[/bold] {report.passed_checks}/{report.total_checks} checks passed in {report.duration_s:.2f}s.")
        if report.passed:
            console.print(f"\n[bold green]★ DATASET OFFICIALLY CERTIFIED: [{report.certified_level}] ★[/bold green]")
            console.print(f"[green][✓] Dataset fully approved and recognized for official MTEval benchmark evaluation.[/green]")
            console.print(f"[dim]Certificate stamped at: {target_path / 'CERTIFICATE.json'}[/dim]\n")
        else:
            console.print(f"\n[bold red]✗ DATASET CERTIFICATION FAILED: [{report.certified_level}] ✗[/bold red]")
            console.print(f"[red]Dataset does NOT meet the rigorous ground-truth criteria. Fix failed checks above.[/red]\n")
            raise typer.Exit(code=1)

    @dataset_app.command("push-zenodo")
    def push_zenodo_cli(
        file: Optional[str] = typer.Option(None, "--file", "-f", help="Specific tarball file to upload (.tar.gz)"),
        all_packages: bool = typer.Option(False, "--all", "-a", help="Upload all packages in dist/packages/"),
        sandbox: bool = typer.Option(False, "--sandbox", help="Upload to Zenodo Sandbox"),
        token: Optional[str] = typer.Option(None, "--token", help="Zenodo Personal Access Token"),
        record_id: Optional[str] = typer.Option(None, "--record-id", "-r", help="Existing deposition ID to upload into"),
        publish: bool = typer.Option(False, "--publish", help="Publish immediately (irreversible)")
    ):
        """Upload certified benchmark dataset tarball(s) to Zenodo."""
        from mteval.data_loader.zenodo_uploader import ZenodoUploader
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
        subject: str = typer.Option(..., "--subject", "-s", help="Subject ID (e.g., pocketfft, sqlite, lapack)"),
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

        # dataset
        ds_parser = subparsers.add_parser("dataset", help="Dataset commands")
        ds_sub = ds_parser.add_subparsers(dest="ds_command")
        
        # dataset list
        list_p = ds_sub.add_parser("list", help="List benchmark subjects")
        list_p.add_argument("--tier", "-t", help="Filter by tier")
        list_p.add_argument("--domain", "-d", help="Filter by domain")

        # dataset download
        dl_p = ds_sub.add_parser("download", help="Download benchmark datasets")
        dl_p.add_argument("subject", nargs="?", help="Subject to download")
        dl_p.add_argument("--tier", "-t", help="Filter by tier")
        dl_p.add_argument("--domain", "-d", help="Filter by domain")
        dl_p.add_argument("--all", "-a", action="store_true", help="Download all")
        dl_p.add_argument("--force", "-f", action="store_true", help="Force re-download")
        dl_p.add_argument("--record-id", "-r", default=DEFAULT_ZENODO_RECORD, help="Zenodo record ID")
        dl_p.add_argument("--token", help="Zenodo Personal Access Token")
        dl_p.add_argument("--sandbox", action="store_true", help="Use Zenodo Sandbox environment")

        # dataset audit
        audit_p = ds_sub.add_parser("audit", help="Run 5-Pillar Quality Certification Gatekeeper")
        audit_p.add_argument("target", help="Subject ID or local path to subject directory")
        audit_p.add_argument("--skip-exec", action="store_true", help="Skip live execution test")

        # dataset validate
        val_p = ds_sub.add_parser("validate", help="Validate subject against MTEval Common Template")
        val_p.add_argument("target", help="Subject ID or local path to subject directory")

        # dataset push-zenodo
        pz_p = ds_sub.add_parser("push-zenodo", help="Upload certified benchmark dataset tarball(s) to Zenodo")
        pz_p.add_argument("--file", "-f", help="Specific tarball file to upload (.tar.gz)")
        pz_p.add_argument("--all", "-a", action="store_true", help="Upload all packages in dist/packages/")
        pz_p.add_argument("--sandbox", action="store_true", help="Upload to Zenodo Sandbox")
        pz_p.add_argument("--token", help="Zenodo Personal Access Token")
        pz_p.add_argument("--record-id", "-r", help="Existing deposition ID to upload into")
        pz_p.add_argument("--publish", action="store_true", help="Publish immediately (irreversible)")

        # dataset audit
        audit_p = ds_sub.add_parser("audit", help="Run 5-Pillar Quality Certification Gatekeeper")
        audit_p.add_argument("target", help="Subject ID or local path to subject directory")
        audit_p.add_argument("--skip-exec", action="store_true", help="Skip live execution test")

        # dataset validate
        val_p = ds_sub.add_parser("validate", help="Validate subject against MTEval Common Template")
        val_p.add_argument("target", help="Subject ID or local path to subject directory")

        # dataset push-zenodo
        pz_p = ds_sub.add_parser("push-zenodo", help="Upload certified benchmark dataset tarball(s) to Zenodo")
        pz_p.add_argument("--file", "-f", help="Specific tarball file to upload (.tar.gz)")
        pz_p.add_argument("--all", "-a", action="store_true", help="Upload all packages in dist/packages/")
        pz_p.add_argument("--sandbox", action="store_true", help="Upload to Zenodo Sandbox")
        pz_p.add_argument("--token", help="Zenodo Personal Access Token")
        pz_p.add_argument("--record-id", "-r", help="Existing deposition ID to upload into")
        pz_p.add_argument("--publish", action="store_true", help="Publish immediately (irreversible)")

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
        elif args.command == "dataset":
            if args.ds_command == "list":
                cat = Catalog.load()
                subjects = cat.filter_subjects(tier=args.tier, domain=args.domain) if (args.tier or args.domain) else [
                    dict(meta, id=sid) for sid, meta in cat.subjects.items()
                ]
                print(f"{'Subject':<14} | {'Tier':<12} | {'Domain':<16} | {'LOC':>8} | {'Status'}")
                print("-" * 65)
                for s in subjects:
                    status = "[Cached]" if is_subject_cached(s["id"]) else "[Remote]"
                    print(f"{s['id']:<14} | {s.get('tier', ''):<12} | {s.get('domain', ''):<16} | {s.get('loc', 0):>8} | {status}")
            elif args.ds_command == "download":
                client = ZenodoClient(token=getattr(args, "token", None), use_sandbox=getattr(args, "sandbox", False))
                if args.subject:
                    client.download_subject(args.subject, record_id=args.record_id, force=args.force)
                else:
                    client.download_filtered(tier=args.tier, domain=args.domain, all_subjects=args.all, record_id=args.record_id, force=args.force)
            elif args.ds_command == "audit":
                from mteval.data_loader.quality import audit_dataset
                target_path = Path(args.target)
                if not target_path.exists() or not target_path.is_dir():
                    target_path = get_subject_dir(args.target)
                if not target_path.exists():
                    print(f"Error: Target subject path '{target_path}' not found.")
                    sys.exit(1)
                report = audit_dataset(target_path, live_exec_test=not args.skip_exec)
                for r in report.results:
                    status_str = "PASS" if r.passed else "FAIL"
                    print(f"[{status_str}] {r.check_id:<5} {r.name}: {r.details}")
                print(f"\nDecision: {report.certified_level} ({report.passed_checks}/{report.total_checks} passed in {report.duration_s:.2f}s)")
                if not report.passed:
                    sys.exit(1)
            elif args.ds_command == "validate":
                from mteval.data_loader.template import validate_template
                target_path = Path(args.target)
                if not target_path.exists() or not target_path.is_dir():
                    target_path = get_subject_dir(args.target)
                if not target_path.exists():
                    print(f"Error: Target subject path '{target_path}' not found.")
                    sys.exit(1)
                valid, errors = validate_template(target_path)
                if valid:
                    print(f"[✓] Target '{target_path}' conforms to MTEval Common Template.")
                else:
                    print(f"[✗] Target '{target_path}' failed template validation:")
                    for e in errors:
                        print(f"  - {e}")
                    sys.exit(1)
            elif args.ds_command == "push-zenodo":
                from mteval.data_loader.zenodo_uploader import ZenodoUploader
                tok = args.token or os.environ.get("ZENODO_TOKEN")
                if not tok:
                    print("Error: ZENODO_TOKEN is required to deposit files on Zenodo.")
                    print("Please set your token with: export ZENODO_TOKEN=\"your_token\" or pass --token <token>.")
                    url = "https://sandbox.zenodo.org/account/settings/applications/tokens/new/" if args.sandbox else "https://zenodo.org/account/settings/applications/tokens/new/"
                    print(f"Generate a token at: {url}")
                    sys.exit(1)
                uploader = ZenodoUploader(token=tok, use_sandbox=args.sandbox)
                files_to_upload = []
                if args.file:
                    p = Path(args.file)
                    if not p.exists():
                        print(f"Error: File '{p}' not found.")
                        sys.exit(1)
                    files_to_upload.append(p)
                elif args.all:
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
                    print("Error: No .tar.gz dataset packages found to upload.")
                    sys.exit(1)
                try:
                    uploader.deposit_packages(files=files_to_upload, deposition_id=args.record_id, publish=args.publish)
                except Exception as e:
                    print(f"Zenodo upload error: {e}")
                    sys.exit(1)
            else:
                ds_parser.print_help()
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
