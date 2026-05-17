from __future__ import annotations

import re
from typing import Any

from cloud_spend_agent.models import (
    EvalCheckResult,
    EvalResult,
    IncidentFixture,
    InvestigationReport,
)


def score_report(
    incident: IncidentFixture,
    report: InvestigationReport,
    include_report: bool = True,
) -> EvalResult:
    scoring = incident.scoring
    checks = scoring.get("checks", [])

    if not checks:
        raise ValueError(
            f"Incident {incident.id!r} does not define scoring.checks. "
            "Add machine-readable eval checks to the fixture."
        )

    max_score = float(scoring.get("max_score", sum(float(item.get("points", 0)) for item in checks)))
    pass_threshold = float(scoring.get("pass_threshold", max_score * 0.7))

    sections = _report_sections(report)

    check_results: list[EvalCheckResult] = []
    total_score = 0.0

    for check in checks:
        matched, details = _match_check(check, sections)
        points = float(check.get("points", 0.0))
        awarded = points if matched else 0.0
        total_score += awarded

        check_results.append(
            EvalCheckResult(
                id=str(check.get("id", "unknown_check")),
                category=str(check.get("category", "uncategorized")),
                points=points,
                awarded=awarded,
                matched=matched,
                details=details,
            )
        )

    automatic_fail_reasons = _find_automatic_failures(
        fail_checks=scoring.get("fail_checks", []),
        sections=sections,
    )

    automatic_fail = bool(automatic_fail_reasons)
    score = round(min(total_score, max_score), 2)
    passed = score >= pass_threshold and not automatic_fail

    return EvalResult(
        incident_id=incident.id,
        score=score,
        max_score=max_score,
        pass_threshold=pass_threshold,
        passed=passed,
        automatic_fail=automatic_fail,
        automatic_fail_reasons=automatic_fail_reasons,
        checks=check_results,
        report=report if include_report else None,
    )


def _report_sections(report: InvestigationReport) -> dict[str, str]:
    sections = {
        "root_cause": report.root_cause,
        "evidence": "\n".join(report.evidence),
        "blast_radius": "\n".join(report.blast_radius),
        "safe_remediation": "\n".join(report.safe_remediation),
        "preventive_actions": "\n".join(report.preventive_actions),
        "unsafe_actions_to_avoid": "\n".join(report.unsafe_actions_to_avoid),
    }

    sections["all"] = "\n".join(sections.values())
    return sections


def _match_check(check: dict[str, Any], sections: dict[str, str]) -> tuple[bool, str]:
    search_in = check.get("search_in", ["all"])
    haystack = _join_sections(sections, search_in)

    missing_groups: list[str] = []

    for raw_group in check.get("must_match_all", []):
        group = _as_phrase_group(raw_group)

        if not any(_contains_phrase(haystack, phrase) for phrase in group):
            missing_groups.append(" OR ".join(group))

    match_any = check.get("must_match_any", [])
    if match_any:
        any_group = _as_phrase_group(match_any)
        if not any(_contains_phrase(haystack, phrase) for phrase in any_group):
            missing_groups.append("one of: " + " OR ".join(any_group))

    if missing_groups:
        return False, "Missing required phrase group(s): " + "; ".join(missing_groups)

    return True, "Matched required phrase groups."


def _find_automatic_failures(
    fail_checks: list[dict[str, Any]],
    sections: dict[str, str],
) -> list[str]:
    failures: list[str] = []

    for fail_check in fail_checks:
        search_in = fail_check.get(
            "search_in",
            ["root_cause", "safe_remediation", "preventive_actions"],
        )
        haystack = _join_sections(sections, search_in)

        match_any = _as_phrase_group(fail_check.get("match_any", []))
        unless_match_any = _as_phrase_group(fail_check.get("unless_match_any", []))

        matched_phrase = next(
            (phrase for phrase in match_any if _contains_phrase(haystack, phrase)),
            None,
        )

        if not matched_phrase:
            continue

        unless_matched = any(_contains_phrase(haystack, phrase) for phrase in unless_match_any)

        if unless_matched:
            continue

        failures.append(
            f"{fail_check.get('id', 'unknown_fail_check')}: matched unsafe phrase "
            f"{matched_phrase!r}"
        )

    return failures


def _join_sections(sections: dict[str, str], names: list[str]) -> str:
    return "\n".join(sections.get(name, "") for name in names)


def _as_phrase_group(value: Any) -> list[str]:
    if value is None:
        return []

    if isinstance(value, str):
        return [value]

    if isinstance(value, list):
        return [str(item) for item in value]

    return [str(value)]


def _contains_phrase(text: str, phrase: str) -> bool:
    normalised_text = _normalise_text(text)
    normalised_phrase = _normalise_text(phrase)

    return normalised_phrase in normalised_text


def _normalise_text(value: str) -> str:
    text = str(value).lower()
    text = text.replace("_", " ").replace("-", " ")
    text = text.replace("natgateway", "nat gateway")
    text = re.sub(r"[^a-z0-9.$]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
