from cloud_spend_agent.evals.runner import golden_report_from_incident
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def test_inc005_fixture_loads() -> None:
    incident = load_incident("inc005")

    assert incident.id == "inc005_rds_manual_snapshots_retained_after_blue_green_migration"
    assert incident.region == "eu-west-2"
    assert incident.alert.service == "Amazon Relational Database Service"
    assert len(incident.tool_responses) == 7


def test_inc005_fixture_backend_returns_rds_snapshot_data() -> None:
    incident = load_incident("inc005")
    backend = FixtureToolBackend(incident)

    response = backend.call("list_rds_snapshots_by_age_and_tags", {})

    assert response["tool"] == "list_rds_snapshots_by_age_and_tags"
    assert "orders-db-bluegreen-20260518" in str(response)
    assert "76800" in str(response)
    assert "conclusion_hint" not in str(response)


def test_inc005_golden_report_scores_as_pass() -> None:
    incident = load_incident("inc005")
    report = golden_report_from_incident(incident)

    result = score_report(incident, report)

    assert result.passed
    assert result.score >= 9.0
    assert not result.automatic_fail
