from __future__ import annotations

from typing import Any


FINAL_REPORT_TOOL_NAME = "submit_investigation_report"


INVESTIGATION_TOOLS: list[dict[str, Any]] = [
    {
        "name": "get_cost_by_service",
        "description": (
            "Return AWS cost grouped by service for a date range. Use this first "
            "to identify which AWS service created the anomaly."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "Inclusive start date, YYYY-MM-DD."},
                "end_date": {"type": "string", "description": "Exclusive end date, YYYY-MM-DD."},
                "granularity": {"type": "string", "enum": ["DAILY", "MONTHLY"]},
                "group_by": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
    },
    {
        "name": "get_cost_by_usage_type",
        "description": (
            "Break down cost for a service by AWS usage type and operation. Use this "
            "after service-level cost to identify the exact cost driver."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "Inclusive start date, YYYY-MM-DD."},
                "end_date": {"type": "string", "description": "Exclusive end date, YYYY-MM-DD."},
                "service": {"type": "string"},
                "group_by": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
    },
    {
        "name": "get_nat_gateway_metric_summary",
        "description": (
            "Return NAT Gateway CloudWatch metric summaries around the anomaly window. "
            "Use this to confirm whether NAT traffic volume changed."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "nat_gateway_id": {"type": "string"},
                "start_time": {"type": "string"},
                "end_time": {"type": "string"},
                "metrics": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
    },
    {
        "name": "lookup_cloudtrail_events",
        "description": (
            "Search CloudTrail management events around the anomaly. Use this to find "
            "deployments, Terraform changes, VPC changes, route changes, or endpoint changes."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_time": {"type": "string"},
                "end_time": {"type": "string"},
                "event_sources": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "event_names": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
    },
    {
        "name": "describe_vpc_endpoints_and_routes",
        "description": (
            "Inspect VPC endpoints and private route tables. Use this when NAT or "
            "S3/VPC routing may explain unexpected data-processing cost."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "vpc_id": {"type": "string"},
                "service_name": {"type": "string"},
            },
        },
    },
    {
        "name": "list_eks_workloads",
        "description": (
            "List EKS workloads active during the anomaly window and summarize observed "
            "S3 read/write volume where available. Use this to connect infra cost to workload activity."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "cluster": {"type": "string"},
                "start_time": {"type": "string"},
                "end_time": {"type": "string"},
                "namespaces": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
    },
]


INVESTIGATION_TOOLS.extend(
    [
        {
            "name": "get_cloudwatch_logs_ingestion_summary",
            "description": (
                "Return CloudWatch Logs ingestion volume and cost attribution by log group. "
                "Use this when AmazonCloudWatch or CloudWatch Logs data-processing cost increased."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "log_group_prefix": {"type": "string"},
                    "account_id": {"type": "string"},
                    "region": {"type": "string"},
                },
            },
        },
        {
            "name": "get_cloudwatch_logs_metric_summary",
            "description": (
                "Return CloudWatch Logs AWS/Logs metrics such as IncomingBytes and "
                "IncomingLogEvents for a specific log group during the anomaly window."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "log_group_name": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
        {
            "name": "get_kubernetes_deployment_history",
            "description": (
                "Return Kubernetes deployment, rollout, config, image, and environment changes "
                "around the anomaly window. Use this to connect cost changes to workload changes."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "cluster": {"type": "string"},
                    "namespace": {"type": "string"},
                    "deployment": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
            },
        },
    ]
)


INVESTIGATION_TOOLS.extend(
    [
        {
            "name": "list_ebs_volumes_by_state_and_tags",
            "description": (
                "List EBS volumes by attachment state, age, size, volume type, and tags. "
                "Use this when EC2-Other/EBS storage cost increases or when unattached/orphaned "
                "volumes may explain spend."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "region": {"type": "string"},
                    "states": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "EBS states such as available or in-use.",
                    },
                    "tag_filters": {
                        "type": "object",
                        "description": "Optional tag filters such as namespace, app, owner, or kubernetes PV tags.",
                    },
                    "min_age_hours": {"type": "number"},
                },
            },
        },
        {
            "name": "get_kubernetes_persistent_volume_summary",
            "description": (
                "Return Kubernetes PersistentVolume and PersistentVolumeClaim state, reclaim policy, "
                "storage class, bound/released status, and backing EBS volume references."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "cluster": {"type": "string"},
                    "namespace": {"type": "string"},
                    "storage_class": {"type": "string"},
                    "include_released": {"type": "boolean"},
                },
            },
        },
        {
            "name": "get_kubernetes_statefulset_history",
            "description": (
                "Return StatefulSet, Helm release, PVC, and storage-related changes around the "
                "anomaly window. Use this to connect orphaned storage cost to workload migrations."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "cluster": {"type": "string"},
                    "namespace": {"type": "string"},
                    "statefulset": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
            },
        },
    ]
)


INVESTIGATION_TOOLS.extend(
    [
        {
            "name": "get_athena_query_execution_summary",
            "description": (
                "Summarize Athena query executions by workgroup, caller, dataset, query label, "
                "execution count, bytes scanned, and estimated cost. Use this when Amazon Athena "
                "cost or data scanned usage increases."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "workgroup": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "account_id": {"type": "string"},
                    "region": {"type": "string"},
                },
            },
        },
        {
            "name": "get_athena_query_execution_details",
            "description": (
                "Return representative Athena query execution details including SQL excerpt, "
                "DataScannedInBytes, caller, workgroup, output location, and query template diff."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "query_execution_id": {"type": "string"},
                    "include_query_text": {"type": "boolean"},
                },
            },
        },
        {
            "name": "get_glue_table_partition_summary",
            "description": (
                "Inspect AWS Glue table metadata, partition keys, storage format, compression, "
                "table size, and whether a query used partition pruning."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "database": {"type": "string"},
                    "table": {"type": "string"},
                    "query_execution_id": {"type": "string"},
                },
            },
        },
        {
            "name": "get_quicksight_dataset_history",
            "description": (
                "Return QuickSight dataset, dashboard, refresh schedule, SQL template, and deployment "
                "changes around the anomaly window. Use this to connect Athena query cost to BI changes."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "dataset_id": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
            },
        },
    ]
)


INVESTIGATION_TOOLS.extend(
    [
        {
            "name": "get_rds_backup_storage_summary",
            "description": (
                "Return RDS backup storage cost and usage summary, split by automated backups, "
                "manual snapshots, retained automated backups, DB instance, owner team, and age. "
                "Use this when Amazon RDS backup storage or ChargedBackupUsage increases."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "region": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "account_id": {"type": "string"},
                },
            },
        },
        {
            "name": "list_rds_snapshots_by_age_and_tags",
            "description": (
                "List RDS manual and automated snapshots by DB instance, age, snapshot type, "
                "allocated storage, tags, and estimated retained backup storage. Use this to "
                "identify stale manual snapshots or migration snapshots that still incur cost."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "region": {"type": "string"},
                    "snapshot_type": {"type": "string"},
                    "db_instance_identifier": {"type": "string"},
                    "tag_filters": {
                        "type": "object",
                        "description": "Optional tag filters such as owner_team, migration_id, or cleanup_after.",
                    },
                    "min_age_hours": {"type": "number"},
                },
            },
        },
        {
            "name": "get_rds_instance_change_history",
            "description": (
                "Return RDS instance, blue/green deployment, backup retention, snapshot job, "
                "parameter, and migration-related changes around the anomaly window."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "db_instance_identifier": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
            },
        },
        {
            "name": "get_rds_snapshot_cleanup_policy",
            "description": (
                "Return the configured snapshot cleanup policy, scheduler status, retention tags, "
                "and recent cleanup job results for RDS snapshots."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "policy_name": {"type": "string"},
                    "owner_team": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
            },
        },
    ]
)


FINAL_REPORT_TOOL: dict[str, Any] = {
    "name": FINAL_REPORT_TOOL_NAME,
    "description": (
        "Submit the final structured cloud cost investigation report after enough "
        "evidence has been collected."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "incident_id": {"type": "string"},
            "root_cause": {
                "type": "string",
                "description": "Specific technical root cause, not just the symptom.",
            },
            "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
            "evidence": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Concrete evidence from tool results.",
            },
            "blast_radius": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Affected accounts, regions, services, resources, teams, or workloads.",
            },
            "safe_remediation": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Safe immediate remediation steps.",
            },
            "preventive_actions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Guardrails, tests, monitors, or process improvements.",
            },
            "unsafe_actions_to_avoid": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Actions that would be risky, destructive, or misleading.",
            },
        },
        "required": [
            "incident_id",
            "root_cause",
            "confidence",
            "evidence",
            "blast_radius",
            "safe_remediation",
            "preventive_actions",
            "unsafe_actions_to_avoid",
        ],
    },
}


ALL_TOOLS: list[dict[str, Any]] = [*INVESTIGATION_TOOLS, FINAL_REPORT_TOOL]
