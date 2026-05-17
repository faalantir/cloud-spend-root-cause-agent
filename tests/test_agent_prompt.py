from cloud_spend_agent.agent.prompts import build_investigation_prompt
from cloud_spend_agent.fixtures import load_incident


def test_investigation_prompt_does_not_leak_golden_answer_or_fixture_data() -> None:
    incident = load_incident("inc001")

    prompt = build_investigation_prompt(incident)

    assert incident.title not in prompt
    assert "golden" not in prompt
    assert "scoring" not in prompt
    assert "tool_responses" not in prompt
    assert "route_table_ids defaulted to empty list" not in prompt
    assert "S3 gateway VPC endpoint" not in prompt
