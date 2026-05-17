from __future__ import annotations

import json
from typing import Any, Protocol

import anthropic

from cloud_spend_agent.agent.prompts import SYSTEM_PROMPT, build_investigation_prompt
from cloud_spend_agent.config import settings
from cloud_spend_agent.models import IncidentFixture, InvestigationReport
from cloud_spend_agent.tools.schemas import ALL_TOOLS, FINAL_REPORT_TOOL_NAME


class ToolBackend(Protocol):
    def call(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Run a named investigation tool and return JSON-serializable output."""


class ClaudeCostInvestigator:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        max_tool_calls: int | None = None,
    ) -> None:
        self.api_key = api_key or settings.anthropic_api_key
        self.model = model or settings.claude_model
        self.max_tool_calls = max_tool_calls or settings.max_tool_calls

        if not self.api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Add it to .env before running investigate."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def investigate(
        self,
        incident: IncidentFixture,
        backend: ToolBackend,
    ) -> InvestigationReport:
        messages: list[dict[str, Any]] = [
            {
                "role": "user",
                "content": build_investigation_prompt(incident),
            }
        ]

        investigation_tool_calls = 0
        forced_final_request_sent = False

        while True:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                system=SYSTEM_PROMPT,
                tools=ALL_TOOLS,
                tool_choice={"type": "auto", "disable_parallel_tool_use": True},
                messages=messages,
            )

            tool_uses = [
                block
                for block in response.content
                if getattr(block, "type", None) == "tool_use"
            ]

            if not tool_uses:
                if forced_final_request_sent:
                    text = self._extract_text(response.content)
                    raise RuntimeError(
                        "Claude ended without calling submit_investigation_report. "
                        f"Last response text: {text[:500]}"
                    )

                messages.append({"role": "assistant", "content": response.content})
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            "Please submit the final report now by calling "
                            "submit_investigation_report. Do not print prose."
                        ),
                    }
                )
                forced_final_request_sent = True
                continue

            messages.append({"role": "assistant", "content": response.content})
            tool_results: list[dict[str, Any]] = []

            for tool_use in tool_uses:
                tool_name = str(tool_use.name)
                tool_input = self._normalise_tool_input(tool_use.input)

                if tool_name == FINAL_REPORT_TOOL_NAME:
                    report_payload = dict(tool_input)

                    # The prompt only exposes a public case id like "inc001".
                    # The application owns the real fixture id, so we set it here.
                    report_payload["incident_id"] = incident.id

                    return InvestigationReport.model_validate(report_payload)

                if investigation_tool_calls >= self.max_tool_calls:
                    result = {
                        "error": (
                            "Maximum investigation tool calls reached. "
                            "Use the evidence gathered so far and submit the final report."
                        )
                    }
                else:
                    investigation_tool_calls += 1
                    result = backend.call(tool_name, tool_input)

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": json.dumps(result, default=str),
                    }
                )

            messages.append({"role": "user", "content": tool_results})

    @staticmethod
    def _normalise_tool_input(tool_input: Any) -> dict[str, Any]:
        if isinstance(tool_input, dict):
            return tool_input

        return {"raw_input": tool_input}

    @staticmethod
    def _extract_text(content: Any) -> str:
        text_parts: list[str] = []

        for block in content:
            if getattr(block, "type", None) == "text":
                text_parts.append(str(block.text))

        return "\n".join(text_parts)
