from cloud_spend_agent.fixtures import load_incident
from cloud_spend_agent.tools.fixture_backend import FixtureToolBackend


def test_fixture_backend_returns_tool_data() -> None:
    incident = load_incident("inc001")
    backend = FixtureToolBackend(incident)

    response = backend.call(
        "get_cost_by_usage_type",
        {"service": "EC2-Other"},
    )

    assert response["tool"] == "get_cost_by_usage_type"
    assert response["data"]["rows"][0]["usage_type"] == "EUW2-NatGateway-Bytes"


def test_fixture_backend_hides_conclusion_hints_by_default() -> None:
    incident = load_incident("inc001")
    backend = FixtureToolBackend(incident)

    response = backend.call("get_cost_by_service", {})

    assert "conclusion_hint" not in str(response)
