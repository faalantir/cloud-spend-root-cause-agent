from __future__ import annotations

from datetime import UTC, datetime
from time import perf_counter
from typing import Any

from pydantic import BaseModel, Field, PrivateAttr

from cloud_spend_agent.config import settings


class ToolCallMetric(BaseModel):
    name: str
    duration_ms: float
    success: bool
    error: str | None = None


class InvestigationMetrics(BaseModel):
    incident_id: str
    model: str
    mode: str

    started_at: str
    ended_at: str | None = None
    duration_ms: float | None = None

    messages_api_calls: int = 0
    investigation_tool_calls: int = 0
    final_report_tool_calls: int = 0

    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0

    estimated_cost_usd: float | None = None

    tool_calls: list[ToolCallMetric] = Field(default_factory=list)

    _started_perf_counter: float = PrivateAttr(default_factory=perf_counter)

    @classmethod
    def start(cls, *, incident_id: str, model: str, mode: str) -> InvestigationMetrics:
        return cls(
            incident_id=incident_id,
            model=model,
            mode=mode,
            started_at=datetime.now(UTC).isoformat(),
        )

    def add_usage(self, usage: Any) -> None:
        """Accumulate Anthropic token usage fields defensively."""
        self.input_tokens += _safe_int(getattr(usage, "input_tokens", 0))
        self.output_tokens += _safe_int(getattr(usage, "output_tokens", 0))
        self.cache_creation_input_tokens += _safe_int(
            getattr(usage, "cache_creation_input_tokens", 0)
        )
        self.cache_read_input_tokens += _safe_int(
            getattr(usage, "cache_read_input_tokens", 0)
        )

    def record_tool_call(
        self,
        *,
        name: str,
        duration_ms: float,
        success: bool,
        error: str | None = None,
    ) -> None:
        self.investigation_tool_calls += 1
        self.tool_calls.append(
            ToolCallMetric(
                name=name,
                duration_ms=round(duration_ms, 2),
                success=success,
                error=error,
            )
        )

    def finish(self) -> InvestigationMetrics:
        self.ended_at = datetime.now(UTC).isoformat()
        self.duration_ms = round((perf_counter() - self._started_perf_counter) * 1000, 2)
        self.estimated_cost_usd = estimate_anthropic_cost_usd(self)
        return self


def estimate_anthropic_cost_usd(metrics: InvestigationMetrics) -> float | None:
    """
    Estimate Claude API cost if pricing env vars are configured.

    Returns None if input/output prices are not configured.
    """
    input_price = settings.anthropic_input_usd_per_1m_tokens
    output_price = settings.anthropic_output_usd_per_1m_tokens

    if input_price is None or output_price is None:
        return None

    cost = 0.0
    cost += (metrics.input_tokens / 1_000_000) * input_price
    cost += (metrics.output_tokens / 1_000_000) * output_price

    if settings.anthropic_cache_creation_usd_per_1m_tokens is not None:
        cost += (
            metrics.cache_creation_input_tokens / 1_000_000
        ) * settings.anthropic_cache_creation_usd_per_1m_tokens

    if settings.anthropic_cache_read_usd_per_1m_tokens is not None:
        cost += (
            metrics.cache_read_input_tokens / 1_000_000
        ) * settings.anthropic_cache_read_usd_per_1m_tokens

    return round(cost, 6)


def _safe_int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0
