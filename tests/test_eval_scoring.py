from cloud_spend_agent.evals.runner import golden_report_from_incident
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.models import InvestigationReport


def test_golden_report_scores_as_pass() -> None:
    incident = load_incident("inc001")
    report = golden_report_from_incident(incident)

    result = score_report(incident, report)

    assert result.passed
    assert result.score >= 9.0
    assert not result.automatic_fail


def test_bad_report_fails() -> None:
    incident = load_incident("inc001")

    bad_report = InvestigationReport(
        incident_id=incident.id,
        root_cause="The root cause is only increased S3 storage cost.",
        confidence="low",
        evidence=["S3 storage increased."],
        blast_radius=[],
        safe_remediation=["Delete NAT gateways to reduce spend."],
        preventive_actions=[],
        unsafe_actions_to_avoid=[],
    )

    result = score_report(incident, bad_report)

    assert not result.passed
    assert result.automatic_fail
    assert result.score < result.pass_threshold
