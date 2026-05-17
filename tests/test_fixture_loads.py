from cloud_spend_agent.fixtures import load_incident


def test_inc001_fixture_loads() -> None:
    incident = load_incident("inc001")

    assert incident.id == "inc001_nat_gateway_s3_endpoint_route_removed"
    assert incident.region == "eu-west-2"
    assert incident.alert.service == "EC2-Other"
    assert len(incident.tool_responses) == 6
    assert "S3 gateway VPC endpoint" in incident.golden["root_cause"]["summary"]