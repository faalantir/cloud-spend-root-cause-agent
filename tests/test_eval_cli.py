from pathlib import Path

from typer.testing import CliRunner

from cloud_spend_agent.cli import app

runner = CliRunner()


def test_eval_run_can_score_golden_answer_without_claude() -> None:
    result = runner.invoke(app, ["eval", "run", "--incident-id", "inc001", "--use-golden"])

    assert result.exit_code == 0
    assert "Cloud Spend Agent Eval Summary" in result.output
    assert "inc001_nat_gateway_s3_endpoint_route_removed" in result.output
    assert "PASS" in result.output


def test_eval_run_can_print_json() -> None:
    result = runner.invoke(
        app,
        ["eval", "run", "--incident-id", "inc001", "--use-golden", "--json"],
    )

    assert result.exit_code == 0
    assert "score" in result.output
    assert "passed" in result.output
    assert "inc001_nat_gateway_s3_endpoint_route_removed" in result.output


def test_eval_run_can_write_json_output(tmp_path: Path) -> None:
    output_path = tmp_path / "eval-results.json"

    result = runner.invoke(
        app,
        [
            "eval",
            "run",
            "--incident-id",
            "inc001",
            "--use-golden",
            "--output",
            str(output_path),
        ],
    )

    assert result.exit_code == 0
    assert output_path.exists()
    assert "inc001_nat_gateway_s3_endpoint_route_removed" in output_path.read_text()
