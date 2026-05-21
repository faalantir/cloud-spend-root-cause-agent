from pathlib import Path


def test_readme_exists_and_mentions_core_workflows() -> None:
    readme = Path("README.md").read_text()

    assert "Cloud Spend Root-Cause Agent" in readme
    assert "uv run cloud-spend-agent investigate inc001" in readme
    assert "uv run cloud-spend-agent eval run --use-golden" in readme
    assert "FixtureToolBackend" in readme
    assert "LiveAwsToolBackend" in readme


def test_readme_mentions_all_v0_incidents() -> None:
    readme = Path("README.md").read_text()

    for incident_id in ["inc001", "inc002", "inc003", "inc004", "inc005"]:
        assert incident_id in readme
