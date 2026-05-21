from pathlib import Path
from typing import Annotated

import typer
from rich import print_json
from rich.console import Console

from cloud_spend_agent.agent.claude_agent import ClaudeCostInvestigator
from cloud_spend_agent.config import settings
from cloud_spend_agent.evals.output import render_eval_summary, write_eval_results_json
from cloud_spend_agent.evals.runner import run_evals
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend

app = typer.Typer(help="Cloud Spend Root-Cause Agent")
eval_app = typer.Typer(help="Run agent evaluations.")


@app.command()
def health() -> None:
    """Verify the CLI is installed and importable."""
    typer.echo("cloud-spend-agent CLI is healthy")


@app.command()
def show_fixture(
    incident_id: Annotated[
        str,
        typer.Argument(help="Incident fixture ID or prefix, for example inc001."),
    ] = "inc001",
) -> None:
    """Load and print a synthetic incident fixture."""
    incident = load_incident(incident_id, settings.fixture_dir)
    print_json(data=incident.model_dump())


@app.command()
def investigate(
    incident_id: Annotated[
        str,
        typer.Argument(help="Incident fixture ID or prefix, for example inc001."),
    ] = "inc001",
    show_metrics: Annotated[
        bool,
        typer.Option(
            "--metrics",
            help="Include latency, token, and tool-call metrics in the output.",
        ),
    ] = False,
) -> None:
    """Run the Claude agent against an incident fixture."""
    if settings.agent_mode != "fixture":
        typer.echo(
            f"Only fixture mode is implemented right now. Current AGENT_MODE={settings.agent_mode!r}",
            err=True,
        )
        raise typer.Exit(1)

    incident = load_incident(incident_id, settings.fixture_dir)
    backend = FixtureToolBackend(incident)
    investigator = ClaudeCostInvestigator()

    report = investigator.investigate(incident, backend)

    if show_metrics:
        print_json(
            data={
                "report": report.model_dump(),
                "metrics": investigator.last_metrics.model_dump()
                if investigator.last_metrics
                else None,
            }
        )
        return

    print_json(data=report.model_dump())


@eval_app.command("run")
def eval_run(
    incident_id: Annotated[
        str | None,
        typer.Option(
            "--incident-id",
            "-i",
            help="Incident fixture ID or prefix. Omit to run all fixtures.",
        ),
    ] = None,
    use_golden: Annotated[
        bool,
        typer.Option(
            "--use-golden",
            help="Score the fixture golden answer instead of calling Claude.",
        ),
    ] = False,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Print full JSON eval results instead of the summary table.",
        ),
    ] = False,
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            help="Optional path to write full JSON eval results.",
        ),
    ] = None,
) -> None:
    """Run deterministic evals against one or more incidents."""
    if settings.agent_mode != "fixture":
        typer.echo(
            f"Only fixture eval mode is implemented right now. Current AGENT_MODE={settings.agent_mode!r}",
            err=True,
        )
        raise typer.Exit(1)

    results = run_evals(
        fixture_dir=settings.fixture_dir,
        incident_id=incident_id,
        use_golden=use_golden,
    )

    if output:
        write_eval_results_json(results, output)

    if json_output:
        print_json(data=[result.model_dump() for result in results])
    else:
        render_eval_summary(results, console=Console())

        if output:
            typer.echo(f"\nWrote full eval JSON to {output}")

    if any(not result.passed for result in results):
        raise typer.Exit(1)


app.add_typer(eval_app, name="eval")


if __name__ == "__main__":
    app()
