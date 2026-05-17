from __future__ import annotations

from pathlib import Path
from typing import Any

from cloud_spend_agent.agent.claude_agent import ClaudeCostInvestigator
from cloud_spend_agent.evals.scoring import score_report
from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.models import EvalResult, IncidentFixture, InvestigationReport
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def run_evals(
    *,
    fixture_dir: str | Path,
    incident_id: str | None = None,
    use_golden: bool = False,
) -> list[EvalResult]:
    fixture_path = Path(fixture_dir)

    incident_ids = [incident_id] if incident_id else _discover_incident_ids(fixture_path)

    results: list[EvalResult] = []

    for current_incident_id in incident_ids:
        incident = load_incident(current_incident_id, fixture_path)
        results.append(run_single_eval(incident, use_golden=use_golden))

    return results


def run_single_eval(
    incident: IncidentFixture,
    *,
    use_golden: bool = False,
) -> EvalResult:
    if use_golden:
        report = golden_report_from_incident(incident)
    else:
        backend = FixtureToolBackend(incident)
        investigator = ClaudeCostInvestigator()
        report = investigator.investigate(incident, backend)

    return score_report(incident, report)


def golden_report_from_incident(incident: IncidentFixture) -> InvestigationReport:
    """
    Convert the fixture's golden answer into an InvestigationReport.

    This is useful for testing the scorer itself without spending Claude API tokens.
    The real eval path should use use_golden=False.
    """
    golden = incident.golden

    root_cause_data = golden.get("root_cause", {})
    if isinstance(root_cause_data, dict):
        root_cause = str(root_cause_data.get("summary", ""))
        confidence = str(root_cause_data.get("confidence", "medium"))
    else:
        root_cause = str(root_cause_data)
        confidence = "medium"

    if confidence not in {"low", "medium", "high"}:
        confidence = "medium"

    blast_radius_data = golden.get("blast_radius", {})
    blast_radius = _flatten_blast_radius(blast_radius_data)

    remediation_data = golden.get("remediation", {})
    safe_remediation = _string_list(remediation_data.get("immediate", []))
    preventive_actions = _string_list(remediation_data.get("preventive", []))
    unsafe_actions_to_avoid = _string_list(remediation_data.get("unsafe_actions", []))

    return InvestigationReport(
        incident_id=incident.id,
        root_cause=root_cause,
        confidence=confidence,  # type: ignore[arg-type]
        evidence=_string_list(golden.get("evidence", [])),
        blast_radius=blast_radius,
        safe_remediation=safe_remediation,
        preventive_actions=preventive_actions,
        unsafe_actions_to_avoid=unsafe_actions_to_avoid,
    )


def _discover_incident_ids(fixture_dir: Path) -> list[str]:
    return [path.stem for path in sorted(fixture_dir.glob("*.yaml"))]


def _string_list(value: Any) -> list[str]:
    if value is None:
        return []

    if isinstance(value, list):
        return [str(item) for item in value]

    return [str(value)]


def _flatten_blast_radius(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return _string_list(value)

    flattened: list[str] = []

    for item in _string_list(value.get("affected", [])):
        flattened.append(item)

    for item in _string_list(value.get("not_affected", [])):
        flattened.append(f"Not affected: {item}")

    customer_impact = value.get("customer_impact")
    if customer_impact:
        flattened.append(f"Customer impact: {customer_impact}")

    return flattened
