from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


Severity = Literal["low", "medium", "high", "critical"]
Confidence = Literal["low", "medium", "high"]


class Alert(BaseModel):
    source: str
    monitor_name: str | None = None
    service: str
    anomaly_start: str
    anomaly_end: str
    estimated_spend_usd: float
    expected_spend_usd: float
    impact_usd: float


class ToolResponse(BaseModel):
    tool: str
    purpose: str
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any]


class IncidentFixture(BaseModel):
    id: str
    title: str
    severity: Severity
    account_id: str
    account_name: str
    region: str
    alert: Alert
    investigation_scope: list[str] = Field(default_factory=list)
    tool_responses: list[ToolResponse]
    golden: dict[str, Any]
    scoring: dict[str, Any]


class InvestigationReport(BaseModel):
    incident_id: str
    root_cause: str
    confidence: Confidence
    evidence: list[str] = Field(default_factory=list)
    blast_radius: list[str] = Field(default_factory=list)
    safe_remediation: list[str] = Field(default_factory=list)
    preventive_actions: list[str] = Field(default_factory=list)
    unsafe_actions_to_avoid: list[str] = Field(default_factory=list)