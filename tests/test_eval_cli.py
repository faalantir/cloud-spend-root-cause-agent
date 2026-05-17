from typer.testing import CliRunner

from cloud_spend_agent.cli import app

runner = CliRunner()


def test_eval_run_can_score_golden_answer_without_claude() -> None:
    result = runner.invoke(app, ["eval", "run", "--incident-id", "inc001", "--use-golden"])

    assert result.exit_code == 0
    assert "score" in result.output
    assert "passed" in result.output
