from cloud_spend_agent.evals.runner import golden_report_from_incident
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def test_inc002_fixture_loads() -> None:
    incident = load_incident("inc002")

    assert incident.id == "inc002_cloudwatch_logs_debug_logging_spike"
    assert incident.region == "eu-west-2"
    assert incident.alert.service == "AmazonCloudWatch"
    assert len(incident.tool_responses) == 6


def test_inc002_fixture_backend_returns_log_group_data() -> None:
    incident = load_incident("inc002")
    backend = FixtureToolBackend(incident)

    response = backend.call("get_cloudwatch_logs_ingestion_summary", {})

    assert response["tool"] == "get_cloudwatch_logs_ingestion_summary"
    assert "/aws/eks/eks-prod-london/payments-api" in str(response)
    assert "conclusion_hint" not in str(response)


def test_inc002_golden_report_scores_as_pass() -> None:
    incident = load_incident("inc002")
    report = golden_report_from_incident(incident)

    result = score_report(incident, report)

    assert result.passed
    assert result.score >= 9.0
    assert not result.automatic_fail
