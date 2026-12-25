"""Tests for authenticated dashboard API communication."""

import importlib
import sys
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest

TEST_API_KEY = "a" * 48

DASHBOARD_DIR = Path(__file__).resolve().parents[1] / "dashboard"


@pytest.fixture
def dashboard_modules(monkeypatch):
    """Load dashboard modules with isolated settings."""

    monkeypatch.syspath_prepend(str(DASHBOARD_DIR))

    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv(
        "DASHBOARD_API_BASE_URL",
        "http://127.0.0.1:8000",
    )
    monkeypatch.setenv("DASHBOARD_API_KEY", "")

    monkeypatch.delitem(
        sys.modules,
        "config",
        raising=False,
    )
    monkeypatch.delitem(
        sys.modules,
        "api_client",
        raising=False,
    )

    with patch("dotenv.load_dotenv"):
        config = importlib.import_module("config")
        client_module = importlib.import_module("api_client")

    try:
        yield config, client_module

    finally:
        sys.modules.pop("api_client", None)
        sys.modules.pop("config", None)


def test_local_client_without_api_key(dashboard_modules):
    _, module = dashboard_modules

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            200,
            json={"status": "healthy"},
        )

        client = module.APIClient()
        result = client.get("/health")

    assert result["status"] == "healthy"
    assert request.call_args.kwargs["headers"] == {}


def test_authenticated_client_sends_api_key(
    dashboard_modules,
    monkeypatch,
):
    _, module = dashboard_modules

    monkeypatch.setattr(
        module,
        "API_KEY",
        TEST_API_KEY,
    )

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            200,
            json={"action": "ALLOW"},
        )

        client = module.APIClient()
        result = client.scan_prompt(
            "customer_support",
            "Explain Python programming",
        )

    assert result["action"] == "ALLOW"

    assert request.call_args.kwargs["headers"] == {
        "X-API-Key": TEST_API_KEY,
    }

    assert request.call_args.kwargs["follow_redirects"] is False


def test_cloud_requires_api_key(dashboard_modules):
    config, _ = dashboard_modules

    with pytest.raises(
        ValueError,
        match="API key is required",
    ):
        config.validate_dashboard_configuration(
            app_env="cloud",
            base_url="http://127.0.0.1:8000",
            api_key=None,
        )


def test_remote_http_with_key_is_rejected(dashboard_modules):
    config, _ = dashboard_modules

    with pytest.raises(
        ValueError,
        match="HTTPS is required",
    ):
        config.validate_dashboard_configuration(
            app_env="cloud",
            base_url="http://example.com",
            api_key=TEST_API_KEY,
        )


def test_remote_https_is_accepted(dashboard_modules):
    config, _ = dashboard_modules

    config.validate_dashboard_configuration(
        app_env="cloud",
        base_url="https://example.com",
        api_key=TEST_API_KEY,
    )


@pytest.mark.parametrize(
    ("status_code", "expected_message"),
    [
        (401, "Backend authentication failed"),
        (413, "Request exceeds the permitted size"),
        (429, "Gateway request limit reached"),
    ],
)
def test_access_errors_are_sanitized(
    dashboard_modules,
    status_code,
    expected_message,
):
    _, module = dashboard_modules

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            status_code,
            json={
                "detail": {
                    "message": TEST_API_KEY,
                }
            },
        )

        with pytest.raises(
            module.APIClientError,
            match=expected_message,
        ) as exc:
            module.APIClient().get("/")

    assert TEST_API_KEY not in str(exc.value)


def test_rate_limit_retry_after(dashboard_modules):
    _, module = dashboard_modules

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            429,
            headers={"Retry-After": "42"},
            json={},
        )

        with pytest.raises(
            module.APIClientError,
            match="retry after 42 seconds",
        ):
            module.APIClient().get("/")

    assert request.call_count == 1


def test_invalid_retry_after_is_not_displayed(
    dashboard_modules,
):
    _, module = dashboard_modules

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            429,
            headers={"Retry-After": "invalid-value"},
            json={},
        )

        with pytest.raises(
            module.APIClientError,
            match="Please try again later",
        ) as exc:
            module.APIClient().get("/")

    assert "invalid-value" not in str(exc.value)


def test_existing_gateway_error_is_preserved(
    dashboard_modules,
):
    _, module = dashboard_modules

    with patch.object(module.httpx, "request") as request:
        request.return_value = httpx.Response(
            403,
            json={
                "detail": {
                    "code": "PROMPT_REJECTED",
                    "message": "Prompt rejected by security policy",
                }
            },
        )

        with pytest.raises(
            module.APIClientError,
            match="Prompt rejected by security policy",
        ):
            module.APIClient().gateway_chat(
                "customer_support",
                "Synthetic test prompt",
            )
