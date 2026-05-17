from typer.testing import CliRunner

from cloud_spend_agent.cli import app

runner = CliRunner()


def test_show_fixture_accepts_positional_incident_id() -> None:
    result = runner.invoke(app, ["show-fixture", "inc001"])

    assert result.exit_code == 0
    assert "inc001_nat_gateway_s3_endpoint_route_removed" in result.stdout
