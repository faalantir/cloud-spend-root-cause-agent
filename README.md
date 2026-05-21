# Cloud Spend Root-Cause Agent

A production-style AI agent that investigates AWS cost anomalies like an SRE/FinOps engineer.

The goal is not just to say **"AWS cost went up."** The agent should identify the technical root cause, collect evidence, describe blast radius, and recommend safe remediation.

---

## Why This Project Exists

Cloud cost alerts are often noisy and incomplete. A useful investigation usually requires correlating multiple signals:

- AWS Cost Explorer usage types
- CloudTrail infrastructure changes
- CloudWatch metrics
- VPC routes and endpoints
- EKS workloads
- RDS snapshots and backup storage
- Athena query execution details
- Kubernetes storage state
- deployment history

This project turns a cost anomaly alert into a structured root-cause analysis report using Claude tool use, deterministic fixtures, and eval-driven development.

---

## Current V0 Status

Implemented:

- Python backend
- Claude tool-use investigation loop
- deterministic fixture mode
- five synthetic AWS cost incidents
- senior-SRE golden answers
- eval runner
- deterministic scoring rules
- human-readable eval summary output
- JSON eval output
- CLI commands
- pytest coverage for fixtures, scoring, CLI, and tool schemas

Not implemented yet:

- live AWS read-only backend
- Docker image
- Terraform deployment
- OpenTelemetry metrics
- MCP server exposure
- web UI or Slack integration

---

## Incident Suite

| ID | Scenario | Main Cost Driver |
|---|---|---|
| `inc001` | NAT Gateway spike after S3 gateway endpoint route-table associations were removed | `EC2-Other / NATGateway-Bytes` |
| `inc002` | CloudWatch Logs spike after debug and HTTP body logging were enabled | `AmazonCloudWatch / PutLogEvents` |
| `inc003` | Orphaned EBS gp3 volumes after EKS StatefulSet migration | `EC2-Other / EBS:VolumeUsage.gp3` |
| `inc004` | Athena full-table scan after QuickSight removed partition filter | `Amazon Athena / DataScanned-Bytes` |
| `inc005` | RDS manual snapshots retained after blue/green migration | `Amazon RDS / ChargedBackupUsage` |

Each fixture includes:

- cost anomaly alert
- investigation scope
- synthetic tool responses
- golden senior-SRE answer
- machine-readable scoring checks
- unsafe remediation fail checks

The agent sees only the alert, scope, and tool results. It does **not** see the golden answer or scoring rules.

---

## Architecture

```text
CLI: cloud-spend-agent
    |
    |-- show-fixture
    |      |
    |      |-- fixtures.py
    |      |-- Incident YAML fixture
    |      |-- models.py validates IncidentFixture
    |
    |-- investigate
    |      |
    |      |-- load_incident()
    |      |-- FixtureToolBackend
    |      |-- ClaudeCostInvestigator
    |             |
    |             |-- prompts.py builds investigation prompt
    |             |-- tools/schemas.py exposes tool menu
    |             |-- Claude API
    |                    |
    |                    |-- tool_use request
    |                    |-- backend.call(tool_name, input)
    |                    |-- fixture backend returns canned evidence
    |                    |-- tool_result returned to Claude
    |                    |-- Claude eventually calls submit_investigation_report
    |             |
    |             |-- models.py validates InvestigationReport
    |
    |-- eval run
           |
           |-- evals/runner.py
           |-- run agent or use golden answer
           |-- evals/scoring.py
           |-- EvalResult
           |-- evals/output.py summary table or JSON

Future:
    FixtureToolBackend -> canned YAML evidence
    LiveAwsToolBackend -> boto3 read-only AWS APIs
```

Future live AWS mode should keep the same tool names and swap only the backend implementation.

---

## How Fixture Mode Works

Fixture mode is deterministic and does not call AWS.

```text
Synthetic cost alert
  -> Claude agent
  -> tool request
  -> fixture backend
  -> canned AWS-like evidence
  -> final RCA report
  -> eval scorer
```

This allows repeatable evaluation without AWS credentials or live billing data.

---

## How Claude Tool Use Works

Claude does not directly run Python functions.

Instead:

1. Python sends Claude a list of available tool schemas.
2. Claude returns a structured `tool_use` request.
3. Python executes the requested tool through the backend.
4. Python sends the `tool_result` back to Claude.
5. Claude repeats until it has enough evidence.
6. Claude calls `submit_investigation_report`.
7. Python validates the final report with Pydantic.

The final report is structured as:

```json
{
  "incident_id": "inc001_nat_gateway_s3_endpoint_route_removed",
  "root_cause": "...",
  "confidence": "high",
  "evidence": ["..."],
  "blast_radius": ["..."],
  "safe_remediation": ["..."],
  "preventive_actions": ["..."],
  "unsafe_actions_to_avoid": ["..."]
}
```

---

## Eval System

The eval runner tests whether the agent behaves like a senior SRE/FinOps engineer.

For every fixture, it:

1. loads the incident
2. runs the agent or uses the golden answer
3. captures the final report
4. compares the report to scoring rules
5. checks for unsafe recommendations
6. produces a score and pass/fail result

Eval dimensions:

- root cause
- evidence
- blast radius
- safe remediation
- preventive actions
- unsafe actions to avoid

---

## Local Setup

This project uses `uv`.

```bash
git clone <repo-url>
cd cloud-spend-root-cause-agent

uv python install 3.13
uv python pin 3.13
uv sync
```

Create a local `.env`:

```bash
cp .env.example .env
```

Example `.env`:

```env
AGENT_MODE=fixture
AWS_REGION=eu-west-2
FIXTURE_DIR=fixtures/incidents
ANTHROPIC_API_KEY=
CLAUDE_MODEL=claude-sonnet-4-6
```

Do not commit `.env`.

---

## Commands

Health check:

```bash
uv run cloud-spend-agent health
```

Show a fixture:

```bash
uv run cloud-spend-agent show-fixture inc001
```

Run a real Claude investigation for one incident:

```bash
uv run cloud-spend-agent investigate inc001
```

Run cost-free evals using golden answers:

```bash
uv run cloud-spend-agent eval run --use-golden
```

Run a real Claude eval for one incident:

```bash
uv run cloud-spend-agent eval run --incident-id inc001
```

Run all real Claude evals:

```bash
uv run cloud-spend-agent eval run
```

Print full JSON eval output:

```bash
uv run cloud-spend-agent eval run --use-golden --json
```

Save full JSON eval output:

```bash
uv run cloud-spend-agent eval run --use-golden --output eval-results/golden-latest.json
```

---

## Example Eval Output

Cost-free eval mode:

```bash
uv run cloud-spend-agent eval run --use-golden
```

Example shape:

```text
Cloud Spend Agent Eval Summary

Incident                                                   Score        Threshold   Result   Auto Fail   Failed Checks
inc001_nat_gateway_s3_endpoint_route_removed               10.00/10.00  7.00        PASS     no          0
inc002_cloudwatch_logs_debug_logging_spike                 10.00/10.00  7.00        PASS     no          0
inc003_orphaned_ebs_volumes_after_statefulset_migration    10.00/10.00  7.00        PASS     no          0
inc004_athena_full_table_scan_missing_partition_filter     10.00/10.00  7.00        PASS     no          0
inc005_rds_manual_snapshots_retained_after_blue_green...   10.00/10.00  7.00        PASS     no          0

Overall: 5/5 passed, 0 failed, average score 10.00
```

Real Claude evals may vary slightly because model outputs can vary. To control API cost, run one incident at a time:

```bash
uv run cloud-spend-agent eval run --incident-id inc003
```

---

## Testing

Run unit tests:

```bash
uv run pytest
```

Run linting:

```bash
uv run ruff check .
```

Run type checks:

```bash
uv run mypy src
```

---

## Current Repo Structure

```text
fixtures/
  incidents/
    inc001_...
    inc002_...
    inc003_...
    inc004_...
    inc005_...

src/
  cloud_spend_agent/
    cli.py
    config.py
    fixtures.py
    models.py

    agent/
      claude_agent.py
      prompts.py

    tools/
      fixture_backend.py
      schemas.py

    evals/
      output.py
      runner.py
      scoring.py

docs/
  architecture.mmd
  v0-incident-suite.md

tests/
  test_*.py
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `src/cloud_spend_agent/cli.py` | Command-line entry point. Wires commands to loaders, agent, backend, and eval runner. |
| `src/cloud_spend_agent/config.py` | Reads `.env` and application settings. |
| `src/cloud_spend_agent/models.py` | Pydantic schemas for incidents, reports, and eval results. |
| `src/cloud_spend_agent/fixtures.py` | Loads YAML fixtures from `fixtures/incidents`. |
| `src/cloud_spend_agent/tools/schemas.py` | Defines the menu of tools Claude can request. |
| `src/cloud_spend_agent/tools/fixture_backend.py` | Fake AWS backend. Returns canned tool outputs from YAML. |
| `src/cloud_spend_agent/agent/prompts.py` | Builds the system prompt and initial investigation prompt. |
| `src/cloud_spend_agent/agent/claude_agent.py` | Main Claude tool-use loop. |
| `src/cloud_spend_agent/evals/runner.py` | Runs one or many evals. |
| `src/cloud_spend_agent/evals/scoring.py` | Scores an `InvestigationReport` against fixture scoring rules. |
| `src/cloud_spend_agent/evals/output.py` | Renders eval summary tables and writes JSON output. |

---

## Cost-Control Note

Running all five real Claude evals can cost money because each eval includes:

- tool definitions
- multiple tool calls
- multiple tool results
- final structured report generation

For day-to-day development, use:

```bash
uv run cloud-spend-agent eval run --use-golden
```

For real model checks, run one incident at a time:

```bash
uv run cloud-spend-agent eval run --incident-id inc001
```

Future improvements can include:

- recorded report mode
- response caching
- cheaper model config for smoke tests
- smaller eval subsets

---

## Roadmap

Next milestones:

1. Add README-quality example reports for one or two incidents.
2. Add Dockerfile.
3. Add basic observability for latency, token usage, tool calls, and estimated cost per investigation.
4. Add live AWS read-only backend with boto3.
5. Add Terraform deployment for AWS London region.
6. Add MCP server wrapper for investigation tools.
7. Compare custom tools with AWS Labs MCP servers.

---

## Positioning

This project is designed to demonstrate applied AI engineering with production infrastructure judgment:

- AWS cost investigation
- DevOps/SRE reasoning
- FinOps workflows
- Claude tool use
- eval-driven agent development
- safe remediation
- platform engineering discipline
