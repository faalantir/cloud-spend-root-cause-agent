from __future__ import annotations

from typing import Any

from cloud_spend_agent.models import IncidentFixture


def _strip_fixture_hints(value: Any) -> Any:
    """Remove teaching/eval-only hints before returning fixture data to the agent."""
    if isinstance(value, dict):
        return {
            key: _strip_fixture_hints(inner_value)
            for key, inner_value in value.items()
            if key not in {"conclusion_hint"}
        }

    if isinstance(value, list):
        return [_strip_fixture_hints(item) for item in value]

    return value


class FixtureToolBackend:
    def __init__(self, incident: IncidentFixture, include_hints: bool = False) -> None:
        self.incident = incident
        self.include_hints = include_hints
        self._responses = {item.tool: item for item in incident.tool_responses}

    def call(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if tool_name not in self._responses:
            available = sorted(self._responses)
            return {
                "error": f"Tool {tool_name!r} not found in fixture {self.incident.id!r}.",
                "available_tools": available,
            }

        response = self._responses[tool_name]
        output = response.output if self.include_hints else _strip_fixture_hints(response.output)

        return {
            "incident_id": self.incident.id,
            "tool": response.tool,
            "purpose": response.purpose,
            "input_received": arguments,
            "data": output,
        }