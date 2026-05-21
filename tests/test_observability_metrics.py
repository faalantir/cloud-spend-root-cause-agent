from cloud_spend_agent.observability.metrics import InvestigationMetrics


class FakeUsage:
    input_tokens = 1000
    output_tokens = 250
    cache_creation_input_tokens = 50
    cache_read_input_tokens = 25


def test_investigation_metrics_tracks_usage_and_tool_calls() -> None:
    metrics = InvestigationMetrics.start(
        incident_id="inc-test",
        model="test-model",
        mode="fixture",
    )

    metrics.messages_api_calls += 1
    metrics.add_usage(FakeUsage())
    metrics.record_tool_call(
        name="get_cost_by_service",
        duration_ms=12.345,
        success=True,
    )
    metrics.finish()

    assert metrics.incident_id == "inc-test"
    assert metrics.messages_api_calls == 1
    assert metrics.input_tokens == 1000
    assert metrics.output_tokens == 250
    assert metrics.cache_creation_input_tokens == 50
    assert metrics.cache_read_input_tokens == 25
    assert metrics.investigation_tool_calls == 1
    assert metrics.tool_calls[0].name == "get_cost_by_service"
    assert metrics.duration_ms is not None
