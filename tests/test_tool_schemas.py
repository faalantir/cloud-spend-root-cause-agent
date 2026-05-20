from cloud_spend_agent.tools.schemas import ALL_TOOLS, FINAL_REPORT_TOOL_NAME


def test_tool_schemas_include_core_and_final_report_tools() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "get_cost_by_service" in tool_names
    assert "get_cost_by_usage_type" in tool_names
    assert "lookup_cloudtrail_events" in tool_names
    assert FINAL_REPORT_TOOL_NAME in tool_names


def test_tool_schemas_include_cloudwatch_logs_tools() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "get_cloudwatch_logs_ingestion_summary" in tool_names
    assert "get_cloudwatch_logs_metric_summary" in tool_names
    assert "get_kubernetes_deployment_history" in tool_names


def test_tool_schemas_include_ebs_and_kubernetes_storage_tools() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "list_ebs_volumes_by_state_and_tags" in tool_names
    assert "get_kubernetes_persistent_volume_summary" in tool_names
    assert "get_kubernetes_statefulset_history" in tool_names


def test_tool_schemas_include_athena_glue_and_quicksight_tools() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "get_athena_query_execution_summary" in tool_names
    assert "get_athena_query_execution_details" in tool_names
    assert "get_glue_table_partition_summary" in tool_names
    assert "get_quicksight_dataset_history" in tool_names


def test_tool_schemas_include_rds_backup_and_snapshot_tools() -> None:
    tool_names = {tool["name"] for tool in ALL_TOOLS}

    assert "get_rds_backup_storage_summary" in tool_names
    assert "list_rds_snapshots_by_age_and_tags" in tool_names
    assert "get_rds_instance_change_history" in tool_names
    assert "get_rds_snapshot_cleanup_policy" in tool_names
