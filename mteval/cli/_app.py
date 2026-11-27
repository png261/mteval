"""Typer application objects (commands register themselves on import)."""

import typer


app = typer.Typer(
    name="mteval",
    help="MTEval: Benchmark & Evaluation Framework for Metamorphic Testing Adequacy Criteria.",
    add_completion=False
)


dataset_app = typer.Typer(help="Manage, explore, and download Zenodo benchmark datasets.")


app.add_typer(dataset_app, name="dataset")


if __name__ == "__main__":
    app()
