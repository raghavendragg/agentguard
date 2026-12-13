from fastapi.testclient import TestClient

from agentguard.main import app

client = TestClient(app)


def test_authorized_policy_request():

    response = client.post(
        "/api/v1/policy/evaluate",
        json={
            "agent_id": "customer_support",
            "tool_name": "customer_lookup",
            "action": "read",
        },
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "ALLOW"


def test_unauthorized_policy_request():

    response = client.post(
        "/api/v1/policy/evaluate",
        json={
            "agent_id": "customer_support",
            "tool_name": "transaction_lookup",
            "action": "read",
        },
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "DENY"


def test_unknown_agent_request():

    response = client.post(
        "/api/v1/policy/evaluate",
        json={
            "agent_id": "unknown_agent",
            "tool_name": "customer_lookup",
            "action": "read",
        },
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "DENY"
