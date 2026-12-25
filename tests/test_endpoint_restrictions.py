"""Tests for local and cloud endpoint access restrictions."""

import pytest
from fastapi.testclient import TestClient

from agentguard.access.config import AccessConfig
from agentguard.main import create_app


TEST_API_KEY = "a" * 48

HEADERS = {
    "X-API-Key": TEST_API_KEY,
}

DOCUMENTATION_PATHS = [
    "/docs",
    "/redoc",
    "/openapi.json",
    "/docs/oauth2-redirect",
]


@pytest.fixture
def local_client():
    config = AccessConfig()

    with TestClient(create_app(config)) as client:
        yield client


@pytest.fixture
def cloud_client():
    config = AccessConfig(
        app_env="cloud",
        auth_enabled=True,
        api_key=TEST_API_KEY,
        docs_enabled=False,
        rate_limit_enabled=True,
    )

    with TestClient(create_app(config)) as client:
        yield client


@pytest.mark.parametrize("path", DOCUMENTATION_PATHS)
def test_local_documentation_available(
    local_client,
    path,
):
    response = local_client.get(
        path,
        follow_redirects=False,
    )

    assert response.status_code == 200


@pytest.mark.parametrize("path", DOCUMENTATION_PATHS)
def test_cloud_documentation_requires_authentication(
    cloud_client,
    path,
):
    response = cloud_client.get(
        path,
        follow_redirects=False,
    )

    assert response.status_code == 401

    assert response.json()["detail"]["code"] == "UNAUTHORIZED"


@pytest.mark.parametrize("path", DOCUMENTATION_PATHS)
def test_cloud_documentation_is_disabled(
    cloud_client,
    path,
):
    response = cloud_client.get(
        path,
        headers=HEADERS,
        follow_redirects=False,
    )

    assert response.status_code == 404


def test_public_health_response_is_minimal(
    cloud_client,
):
    response = cloud_client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "service": "agentguard-api",
    }


def test_unknown_endpoint_without_key(
    cloud_client,
):
    response = cloud_client.get(
        "/unknown-endpoint",
        follow_redirects=False,
    )

    assert response.status_code == 401


def test_unknown_endpoint_with_valid_key(
    cloud_client,
):
    response = cloud_client.get(
        "/unknown-endpoint",
        headers=HEADERS,
        follow_redirects=False,
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/health"),
        ("HEAD", "/health"),
        ("GET", "/health/"),
        ("GET", "/health/private"),
    ],
)
def test_health_exemption_is_exact(
    cloud_client,
    method,
    path,
):
    response = cloud_client.request(
        method,
        path,
        follow_redirects=False,
    )

    assert response.status_code == 401


def test_cloud_documentation_routes_not_registered():
    config = AccessConfig(
        app_env="cloud",
        auth_enabled=True,
        api_key=TEST_API_KEY,
        docs_enabled=False,
        rate_limit_enabled=True,
    )

    app = create_app(config)

    registered_paths = {route.path for route in app.routes if hasattr(route, "path")}

    assert registered_paths.isdisjoint(DOCUMENTATION_PATHS)
