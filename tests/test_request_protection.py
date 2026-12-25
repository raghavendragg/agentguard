"""Tests for HTTP request and gateway resource protection."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from agentguard.access.config import AccessConfig
from agentguard.main import create_app

TEST_API_KEY = "a" * 48

HEADERS = {
    "X-API-Key": TEST_API_KEY,
}

GATEWAY_PATH = "/api/v1/gateway/chat"


@pytest.fixture
def protected_client():
    config = AccessConfig(
        app_env="cloud",
        auth_enabled=True,
        api_key=TEST_API_KEY,
        docs_enabled=False,
        max_body_bytes=16384,
        rate_limit_enabled=True,
        rate_limit_requests=5,
        rate_limit_window_seconds=60,
    )

    with TestClient(create_app(config)) as client:
        yield client


def test_oversized_declared_body(protected_client):
    response = protected_client.post(
        GATEWAY_PATH,
        headers=HEADERS,
        content=b"x" * 16385,
    )

    assert response.status_code == 413
    assert response.json()["detail"]["code"] == "REQUEST_TOO_LARGE"


def test_oversized_actual_body(protected_client):
    response = protected_client.post(
        GATEWAY_PATH,
        headers={
            **HEADERS,
            "Content-Length": "10",
        },
        content=b"x" * 16385,
    )

    assert response.status_code == 413


def test_body_without_content_length(protected_client):
    def chunks():
        yield b"x" * 10000
        yield b"x" * 10000

    response = protected_client.post(
        GATEWAY_PATH,
        headers=HEADERS,
        content=chunks(),
    )

    assert response.status_code == 413


def test_exact_body_limit_is_accepted(protected_client):
    response = protected_client.post(
        GATEWAY_PATH,
        headers={
            **HEADERS,
            "Content-Type": "application/json",
        },
        content=b" " * 16384,
    )

    # Body limit permits the request.
    # Existing JSON validation rejects invalid content.
    assert response.status_code == 422


def test_invalid_content_length(protected_client):
    response = protected_client.post(
        GATEWAY_PATH,
        headers={
            **HEADERS,
            "Content-Length": "invalid",
        },
        content=b"{}",
    )

    assert response.status_code == 400

    assert response.json()["detail"]["code"] == "INVALID_CONTENT_LENGTH"


def test_authentication_precedes_body_validation(
    protected_client,
):
    response = protected_client.post(
        GATEWAY_PATH,
        content=b"x" * 20000,
    )

    assert response.status_code == 401


def test_oversized_request_does_not_create_gateway(
    protected_client,
):
    with patch("agentguard.api.gateway_routes.GatewayService") as service:
        response = protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            content=b"x" * 20000,
        )

    assert response.status_code == 413
    service.assert_not_called()


def test_gateway_rate_limit(protected_client):
    # Invalid schema deliberately avoids real inference.
    for _ in range(5):
        response = protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            json={},
        )

        assert response.status_code == 422

    response = protected_client.post(
        GATEWAY_PATH,
        headers=HEADERS,
        json={},
    )

    assert response.status_code == 429

    assert response.json()["detail"]["code"] == "RATE_LIMIT_EXCEEDED"

    assert 1 <= int(response.headers["Retry-After"]) <= 60


def test_unauthorized_requests_do_not_consume_slots(
    protected_client,
):
    for _ in range(6):
        response = protected_client.post(
            GATEWAY_PATH,
            json={},
        )

        assert response.status_code == 401

    response = protected_client.post(
        GATEWAY_PATH,
        headers=HEADERS,
        json={},
    )

    assert response.status_code == 422


def test_oversized_requests_do_not_consume_slots(
    protected_client,
):
    for _ in range(6):
        response = protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            content=b"x" * 20000,
        )

        assert response.status_code == 413

    response = protected_client.post(
        GATEWAY_PATH,
        headers=HEADERS,
        json={},
    )

    assert response.status_code == 422


def test_rate_limited_request_does_not_create_gateway(
    protected_client,
):
    for _ in range(5):
        protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            json={},
        )

    with patch("agentguard.api.gateway_routes.GatewayService") as service:
        response = protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            json={
                "agent_id": "customer_support",
                "prompt": "Explain artificial intelligence",
            },
        )

    assert response.status_code == 429
    service.assert_not_called()


def test_security_scan_is_not_gateway_rate_limited(
    protected_client,
):
    for _ in range(5):
        protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            json={},
        )

    for _ in range(6):
        response = protected_client.post(
            "/api/v1/security/scan",
            headers=HEADERS,
            json={
                "agent_id": "customer_support",
                "prompt": "Explain Python programming",
            },
        )

        assert response.status_code == 200


def test_health_remains_available_after_rate_limit(
    protected_client,
):
    for _ in range(6):
        protected_client.post(
            GATEWAY_PATH,
            headers=HEADERS,
            json={},
        )

    response = protected_client.get("/health")

    assert response.status_code == 200


def test_local_rate_limiting_is_disabled():
    config = AccessConfig()

    with TestClient(create_app(config)) as client:
        for _ in range(7):
            response = client.post(
                GATEWAY_PATH,
                json={},
            )

            assert response.status_code == 422


def test_local_body_limit_remains_enabled():
    config = AccessConfig()

    with TestClient(create_app(config)) as client:
        response = client.post(
            GATEWAY_PATH,
            content=b"x" * 16385,
        )

    assert response.status_code == 413


def test_body_is_preserved_for_valid_request(
    protected_client,
):
    response = protected_client.post(
        "/api/v1/security/scan",
        headers=HEADERS,
        json={
            "agent_id": "customer_support",
            "prompt": "Explain Python programming",
        },
    )

    assert response.status_code == 200
    assert response.json()["action"] == "ALLOW"
