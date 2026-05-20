from cloud_spend_agent.evals.runner import golden_report_from_incident
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def test_inc003_fixture_loads() -> None:
    incident = load_incident("inc003")

    assert incident.id == "inc003_orphaned_ebs_volumes_after_statefulset_migration"
    assert incident.region == "eu-west-2"
    assert incident.alert.service == "EC2-Other"
    assert len(incident.tool_responses) == 7


def test_inc003_fixture_backend_returns_ebs_inventory_data() -> None:
    incident = load_incident("inc003")
    backend = FixtureToolBackend(incident)

    response = backend.call("list_ebs_volumes_by_state_and_tags", {})

    assert response["tool"] == "list_ebs_volumes_by_state_and_tags"
    assert "vol-0orders001" in str(response)
    assert "14336" in str(response)
    assert "conclusion_hint" not in str(response)


def test_inc003_golden_report_scores_as_pass() -> None:
    incident = load_incident("inc003")
    report = golden_report_from_incident(incident)

    result = score_report(incident, report)

    assert result.passed
    assert result.score >= 9.0
    assert not result.automatic_fail
