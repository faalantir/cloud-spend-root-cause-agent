from cloud_spend_agent.evals.runner import golden_report_from_incident
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def test_inc004_fixture_loads() -> None:
    incident = load_incident("inc004")

    assert incident.id == "inc004_athena_full_table_scan_missing_partition_filter"
    assert incident.region == "eu-west-2"
    assert incident.alert.service == "Amazon Athena"
    assert len(incident.tool_responses) == 7


def test_inc004_fixture_backend_returns_athena_query_summary() -> None:
    incident = load_incident("inc004")
    backend = FixtureToolBackend(incident)

    response = backend.call("get_athena_query_execution_summary", {})

    assert response["tool"] == "get_athena_query_execution_summary"
    assert "quicksight_exec_revenue_dashboard_refresh" in str(response)
    assert "92.6" in str(response) or "92.60" in str(response)
    assert "conclusion_hint" not in str(response)


def test_inc004_golden_report_scores_as_pass() -> None:
    incident = load_incident("inc004")
    report = golden_report_from_incident(incident)

    result = score_report(incident, report)

    assert result.passed
    assert result.score >= 9.0
    assert not result.automatic_fail
