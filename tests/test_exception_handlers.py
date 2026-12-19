from unittest.mock import patch
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from agentguard.main import app


client = TestClient(app)

GATEWAY_URL = "/api/v1/gateway/chat"

PROVIDER_PATH = "agentguard.llm.gateway_service.LLMProvider"

AUDIT_PATH = "agentguard.llm.gateway_service.GatewayAuditAdapter"


@pytest.fixture(autouse=True)
def mock_gateway_dependencies():
    """Prevent real LLM calls and database writes."""

    with (
        patch(PROVIDER_PATH) as provider,
        patch(AUDIT_PATH) as audit_adapter,
    ):
        yield provider, audit_adapter


# TC01: Missing prompt


def test_missing_prompt():
    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
        },
    )

    assert response.status_code == 422

    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"


# TC02: Missing agent identifier


def test_missing_agent_id():
    response = client.post(
        GATEWAY_URL,
        json={
            "prompt": "What is AI?",
        },
    )

    assert response.status_code == 422

    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"


# TC03: Empty prompt


def test_empty_prompt():
    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": "",
        },
    )

    assert response.status_code == 422


# TC04: Whitespace-only prompt


def test_whitespace_prompt():
    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": "   ",
        },
    )

    assert response.status_code == 422


# TC05: Invalid prompt type containing PII


def test_invalid_prompt_type_with_pii():
    email = "demo@example.com"

    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": {
                "email": email,
            },
        },
    )

    assert response.status_code == 422

    assert email not in response.text


# TC06: Invalid input containing secrets


def test_invalid_input_with_secret():
    secret = "example-secret-password-123"

    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": {
                "password": secret,
            },
        },
    )

    assert response.status_code == 422

    assert secret not in response.text
    assert "password" not in response.text


# TC07: Oversized prompt containing sensitive data


def test_oversized_prompt():
    email = "demo@example.com"

    prompt = ("A" * 4001) + email

    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": prompt,
        },
    )

    assert response.status_code == 422

    assert email not in response.text
    assert prompt not in response.text


# TC08: Malformed JSON request


def test_malformed_json():
    response = client.post(
        GATEWAY_URL,
        content='{"prompt": "demo@example.com"',
        headers={
            "Content-Type": "application/json",
        },
    )

    assert response.status_code == 422

    assert "demo@example.com" not in response.text


# TC09: Request ID validation


def test_validation_error_request_id():
    response = client.post(
        GATEWAY_URL,
        json={},
    )

    assert response.status_code == 422

    request_id = response.json()["detail"]["request_id"]

    assert UUID(request_id).version == 4

    assert response.headers["X-Request-ID"] == request_id


# TC10: Unique request identifiers


def test_unique_validation_request_ids():
    response_one = client.post(
        GATEWAY_URL,
        json={},
    )

    response_two = client.post(
        GATEWAY_URL,
        json={},
    )

    assert response_one.status_code == 422
    assert response_two.status_code == 422

    request_id_one = response_one.json()["detail"]["request_id"]

    request_id_two = response_two.json()["detail"]["request_id"]

    assert request_id_one != request_id_two


# TC11: Safe error response structure


def test_sanitized_error_response_structure():
    response = client.post(
        GATEWAY_URL,
        json={},
    )

    assert response.status_code == 422

    detail = response.json()["detail"]

    assert set(detail.keys()) == {
        "request_id",
        "code",
        "message",
    }

    assert detail["code"] == "VALIDATION_ERROR"

    assert detail["message"] == "Request validation failed"


# TC12: Invalid requests never invoke gateway dependencies


def test_invalid_request_does_not_invoke_gateway(
    mock_gateway_dependencies,
):
    provider, audit_adapter = mock_gateway_dependencies

    response = client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": "",
        },
    )

    assert response.status_code == 422

    provider.assert_not_called()
    audit_adapter.assert_not_called()
