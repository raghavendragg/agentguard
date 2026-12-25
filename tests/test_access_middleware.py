"""Tests for application access authentication."""

from unittest.mock import patch
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from agentguard.access.config import AccessConfig
from agentguard.main import create_app

# Synthetic credentials used only for unit testing.
TEST_API_KEY = "a" * 48
INVALID_API_KEY = "b" * 48


@pytest.fixture
def local_client():
    """Create an application with local access defaults."""

    config = AccessConfig()

    with TestClient(create_app(config)) as client:
        yield client


@pytest.fixture
def cloud_client():
    """Create an application with cloud access protection."""

    config = AccessConfig(
        app_env="cloud",
        auth_enabled=True,
        api_key=TEST_API_KEY,
        docs_enabled=False,
        rate_limit_enabled=True,
    )

    with TestClient(create_app(config)) as client:
        yield client


@pytest.fixture
def auth_headers():
    return {
        "X-API-Key": TEST_API_KEY,
    }


def test_local_root_without_api_key(local_client):
    response = local_client.get("/")

    assert response.status_code == 200


def test_local_health_without_api_key(local_client):
    response = local_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_local_security_scan_without_api_key(local_client):
    response = local_client.post(
        "/api/v1/security/scan",
        json={
            "agent_id": "customer_support",
            "prompt": "Explain Python programming",
        },
    )

    assert response.status_code == 200
    assert response.json()["action"] == "ALLOW"


def test_cloud_health_without_api_key(cloud_client):
    response = cloud_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_cloud_root_missing_api_key(cloud_client):
    response = cloud_client.get("/")

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "UNAUTHORIZED"


def test_cloud_root_invalid_api_key(cloud_client):
    response = cloud_client.get(
        "/",
        headers={
            "X-API-Key": INVALID_API_KEY,
        },
    )

    assert response.status_code == 401


def test_cloud_root_valid_api_key(
    cloud_client,
    auth_headers,
):
    response = cloud_client.get(
        "/",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["application"] == "AgentGuard"


def test_cloud_security_scan_with_valid_key(
    cloud_client,
    auth_headers,
):
    response = cloud_client.post(
        "/api/v1/security/scan",
        headers=auth_headers,
        json={
            "agent_id": "customer_support",
            "prompt": "Explain Python programming",
        },
    )

    assert response.status_code == 200
    assert response.json()["action"] == "ALLOW"


def test_duplicate_api_key_headers(cloud_client):
    response = cloud_client.get(
        "/",
        headers=[
            ("X-API-Key", TEST_API_KEY),
            ("X-API-Key", TEST_API_KEY),
        ],
    )

    assert response.status_code == 401


def test_api_key_header_is_case_insensitive(cloud_client):
    response = cloud_client.get(
        "/",
        headers={
            "x-api-key": TEST_API_KEY,
        },
    )

    assert response.status_code == 200


def test_api_key_query_parameter_is_not_accepted(cloud_client):
    response = cloud_client.get(
        "/",
        params={
            "api_key": TEST_API_KEY,
        },
    )

    assert response.status_code == 401


def test_authentication_error_is_sanitized(cloud_client):
    response = cloud_client.get(
        "/",
        headers={
            "X-API-Key": INVALID_API_KEY,
        },
    )

    detail = response.json()["detail"]

    assert response.status_code == 401
    assert detail["code"] == "UNAUTHORIZED"
    assert detail["message"] == "API authentication failed"

    assert str(UUID(detail["request_id"])) == detail["request_id"]
    assert response.headers["X-Request-ID"] == detail["request_id"]
    assert response.headers["Cache-Control"] == "no-store"

    assert TEST_API_KEY not in response.text
    assert INVALID_API_KEY not in response.text


def test_missing_and_invalid_keys_return_same_error(cloud_client):
    missing = cloud_client.get("/")

    invalid = cloud_client.get(
        "/",
        headers={
            "X-API-Key": INVALID_API_KEY,
        },
    )

    assert missing.status_code == invalid.status_code == 401

    assert missing.json()["detail"]["code"] == invalid.json()["detail"]["code"]

    assert missing.json()["detail"]["message"] == invalid.json()["detail"]["message"]


def test_unauthorized_gateway_does_not_create_service(cloud_client):
    with patch("agentguard.api.gateway_routes.GatewayService") as gateway_service:
        response = cloud_client.post(
            "/api/v1/gateway/chat",
            json={
                "agent_id": "customer_support",
                "prompt": "Explain artificial intelligence",
            },
        )

    assert response.status_code == 401
    gateway_service.assert_not_called()


def test_authentication_precedes_schema_validation(cloud_client):
    response = cloud_client.post(
        "/api/v1/gateway/chat",
        json={},
    )

    assert response.status_code == 401


def test_authorized_request_preserves_schema_validation(
    cloud_client,
    auth_headers,
):
    response = cloud_client.post(
        "/api/v1/gateway/chat",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422

    assert response.json()["detail"]["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize(
    ("method", "endpoint"),
    [
        ("GET", "/"),
        ("POST", "/api/v1/security/scan"),
        ("POST", "/api/v1/gateway/chat"),
        ("POST", "/api/v1/policy/evaluate"),
        ("GET", "/api/v1/audit/events"),
        (
            "GET",
            "/api/v1/audit/requests/00000000-0000-0000-0000-000000000000",
        ),
        ("GET", "/api/v1/monitoring/summary"),
        ("GET", "/api/v1/monitoring/agents"),
        ("GET", "/api/v1/monitoring/models"),
        ("GET", "/api/v1/monitoring/trends"),
        ("GET", "/api/v1/redteam/dataset"),
        ("POST", "/api/v1/redteam/run"),
    ],
)
def test_cloud_protected_endpoints_require_authentication(
    cloud_client,
    method,
    endpoint,
):
    response = cloud_client.request(
        method,
        endpoint,
    )

    assert response.status_code == 401


def test_new_or_unknown_routes_are_protected(cloud_client):
    response = cloud_client.get("/future-endpoint")

    assert response.status_code == 401


def test_health_exemption_is_not_prefix_based(cloud_client):
    response = cloud_client.get("/health/private")

    assert response.status_code == 401


def test_health_exemption_is_method_specific(cloud_client):
    response = cloud_client.post("/health")

    assert response.status_code == 401


def test_local_optional_authentication():
    config = AccessConfig(
        auth_enabled=True,
        api_key=TEST_API_KEY,
    )

    with TestClient(create_app(config)) as client:
        missing = client.get("/")

        authorized = client.get(
            "/",
            headers={
                "X-API-Key": TEST_API_KEY,
            },
        )

    assert missing.status_code == 401
    assert authorized.status_code == 200
