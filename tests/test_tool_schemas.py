from cloud_spend_agent.tools.schemas import ALL_TOOLS, FINAL_REPORT_TOOL_NAME


def test_tool_schemas_include_final_report_tool() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "get_cost_by_service" in tool_names
    assert "get_cost_by_usage_type" in tool_names
    assert "lookup_cloudtrail_events" in tool_names
    assert FINAL_REPORT_TOOL_NAME in tool_names
