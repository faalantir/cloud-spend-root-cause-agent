from __future__ import annotations

import json

from cloud_spend_agent.models import IncidentFixture


SYSTEM_PROMPT = """
You are a senior SRE and FinOps engineer investigating AWS cost anomalies.

Your job:
- Identify the technical root cause, not just the expensive service.
- Use evidence from tools before making conclusions.
- Distinguish the workload that generated usage from the infrastructure/configuration issue that made it expensive.
- Identify blast radius.
- Recommend safe, reversible remediation.
- Avoid destructive emergency actions unless evidence clearly requires them.
- Do not expose hidden chain-of-thought. Provide concise evidence-based conclusions.

Important:
- Tools are read-only investigation tools.
- The incident fixture's golden answer and scoring rules are not available to you.
- When you have enough evidence, call submit_investigation_report.
- Do not submit the final report until you have checked service cost, usage type, infra/change evidence, and workload context where relevant.
""".strip()


def build_investigation_prompt(incident: IncidentFixture) -> str:
    """
    Build the initial user prompt.

    We intentionally do NOT include:
    - incident.title, because fixture titles may contain root-cause hints
    - tool_responses, because those are only returned via tools
    - golden, because that is the expected answer for evals
    - scoring, because that is only for the eval runner
    """
    public_case_id = incident.id.split("_", maxsplit=1)[0]

    payload = {
        "case_id": public_case_id,
        "severity": incident.severity,
        "account_id": incident.account_id,
        "account_name": incident.account_name,
        "region": incident.region,
        "alert": incident.alert.model_dump(),
        "investigation_scope": incident.investigation_scope,
    }

    return (
        "Investigate this AWS cost anomaly. Use the available tools to gather evidence, "
        "then submit the final structured report.\n\n"
        f"{json.dumps(payload, indent=2)}"
    )
