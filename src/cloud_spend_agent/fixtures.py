from pathlib import Path

import yaml

from cloud_spend_agent.models import IncidentFixture


def load_incident(
    incident_id: str,
    fixture_dir: str | Path = Path("fixtures/incidents"),
) -> IncidentFixture:
    fixture_path = Path(fixture_dir)
    matches = sorted(fixture_path.glob(f"{incident_id}*.yaml"))

    if not matches:
        available = sorted(path.name for path in fixture_path.glob("*.yaml"))
        raise FileNotFoundError(
            f"No fixture found for incident_id={incident_id!r}. "
            f"Available fixtures: {available}"
        )

    data = yaml.safe_load(matches[0].read_text())
    return IncidentFixture.model_validate(data)