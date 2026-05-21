from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from cloud_spend_agent.models import EvalResult


def render_eval_summary(
    results: list[EvalResult],
    *,
    console: Console | None = None,
) -> None:
    """Render a compact human-readable eval summary table."""
    console = console or Console()

    table = Table(title="Cloud Spend Agent Eval Summary")
    table.add_column("Incident")
    table.add_column("Score")
    table.add_column("Threshold")
    table.add_column("Result")
    table.add_column("Auto Fail")
    table.add_column("Failed Checks")

    for result in results:
        failed_checks = [check for check in result.checks if not check.matched]
        status = "PASS" if result.passed else "FAIL"
        automatic_fail = "yes" if result.automatic_fail else "no"

        table.add_row(
            result.incident_id,
            f"{result.score:.2f}/{result.max_score:.2f}",
            f"{result.pass_threshold:.2f}",
            status,
            automatic_fail,
            str(len(failed_checks)),
        )

    console.print(table)

    total = len(results)
    passed = sum(1 for result in results if result.passed)
    failed = total - passed
    average_score = (
        sum(result.score for result in results) / total
        if total
        else 0.0
    )

    console.print()
    console.print(
        f"Overall: {passed}/{total} passed, {failed} failed, "
        f"average score {average_score:.2f}"
    )

    # Plain full-ID lines are useful for tests, grep, logs, and CI output.
    console.print()
    console.print("Incident results:")

    for result in results:
        status = "PASS" if result.passed else "FAIL"
        console.print(
            f"- {result.incident_id}: {status} "
            f"({result.score:.2f}/{result.max_score:.2f})"
        )

    failing_results = [result for result in results if not result.passed]
    if failing_results:
        console.print()
        console.print("Failed eval details:")

        for result in failing_results:
            console.print(f"- {result.incident_id}")

            if result.automatic_fail_reasons:
                for reason in result.automatic_fail_reasons:
                    console.print(f"  automatic fail: {reason}")

            failed_checks = [check for check in result.checks if not check.matched]
            for check in failed_checks[:10]:
                console.print(f"  missed {check.id}: {check.details}")

            if len(failed_checks) > 10:
                console.print(f"  ... and {len(failed_checks) - 10} more missed checks")


def write_eval_results_json(results: list[EvalResult], output_path: Path) -> None:
    """Write full eval results to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = [result.model_dump() for result in results]

    output_path.write_text(
        json.dumps(payload, indent=2, default=str),
        encoding="utf-8",
    )
