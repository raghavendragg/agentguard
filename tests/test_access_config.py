"""Tests for application access security configuration."""

import pytest
from pydantic import ValidationError

from agentguard.access.config import get_access_config

# Synthetic test value only.
TEST_API_KEY = "a" * 48


@pytest.fixture(autouse=True)
def clean_access_environment(monkeypatch):
    """Isolate tests from developer environment settings."""

    variables = (
        "APP_ENV",
        "API_AUTH_ENABLED",
        "AGENTGUARD_API_KEY",
        "API_MAX_BODY_BYTES",
        "API_DOCS_ENABLED",
        "GATEWAY_RATE_LIMIT_ENABLED",
        "GATEWAY_RATE_LIMIT_REQUESTS",
        "GATEWAY_RATE_LIMIT_WINDOW_SECONDS",
    )

    for variable in variables:
        monkeypatch.delenv(variable, raising=False)

    monkeypatch.setattr(
        "agentguard.access.config.load_dotenv",
        lambda **kwargs: None,
    )


def configure_cloud(monkeypatch):
    monkeypatch.setenv("APP_ENV", "cloud")
    monkeypatch.setenv(
        "AGENTGUARD_API_KEY",
        TEST_API_KEY,
    )


def test_local_default_configuration():
    config = get_access_config()

    assert config.app_env == "local"
    assert config.auth_enabled is False
    assert config.api_key is None
    assert config.docs_enabled is True
    assert config.rate_limit_enabled is False
    assert config.max_body_bytes == 16384


def test_valid_cloud_configuration(monkeypatch):
    configure_cloud(monkeypatch)

    config = get_access_config()

    assert config.app_env == "cloud"
    assert config.auth_enabled is True
    assert config.docs_enabled is False
    assert config.rate_limit_enabled is True
    assert config.rate_limit_requests == 5
    assert config.rate_limit_window_seconds == 60


def test_cloud_missing_api_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "cloud")

    with pytest.raises(
        ValidationError,
        match="AGENTGUARD_API_KEY is required",
    ):
        get_access_config()


def test_cloud_authentication_cannot_be_disabled(
    monkeypatch,
):
    configure_cloud(monkeypatch)
    monkeypatch.setenv("API_AUTH_ENABLED", "false")

    with pytest.raises(
        ValidationError,
        match="authentication is mandatory",
    ):
        get_access_config()


def test_cloud_documentation_cannot_be_enabled(
    monkeypatch,
):
    configure_cloud(monkeypatch)
    monkeypatch.setenv("API_DOCS_ENABLED", "true")

    with pytest.raises(
        ValidationError,
        match="documentation must be disabled",
    ):
        get_access_config()


def test_cloud_rate_limit_cannot_be_disabled(
    monkeypatch,
):
    configure_cloud(monkeypatch)
    monkeypatch.setenv(
        "GATEWAY_RATE_LIMIT_ENABLED",
        "false",
    )

    with pytest.raises(
        ValidationError,
        match="rate limiting is mandatory",
    ):
        get_access_config()


def test_short_api_key(monkeypatch):
    configure_cloud(monkeypatch)
    monkeypatch.setenv(
        "AGENTGUARD_API_KEY",
        "short-key",
    )

    with pytest.raises(
        ValidationError,
        match="32 to 256 characters",
    ):
        get_access_config()


def test_api_key_with_whitespace(monkeypatch):
    configure_cloud(monkeypatch)
    monkeypatch.setenv(
        "AGENTGUARD_API_KEY",
        TEST_API_KEY + " ",
    )

    with pytest.raises(
        ValidationError,
        match="without whitespace",
    ):
        get_access_config()


def test_local_optional_authentication(monkeypatch):
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv("API_AUTH_ENABLED", "true")
    monkeypatch.setenv(
        "AGENTGUARD_API_KEY",
        TEST_API_KEY,
    )

    config = get_access_config()

    assert config.auth_enabled is True
    assert config.docs_enabled is True


def test_invalid_body_size(monkeypatch):
    monkeypatch.setenv("API_MAX_BODY_BYTES", "0")

    with pytest.raises(ValidationError):
        get_access_config()


def test_invalid_rate_limit(monkeypatch):
    monkeypatch.setenv(
        "GATEWAY_RATE_LIMIT_REQUESTS",
        "0",
    )

    with pytest.raises(ValidationError):
        get_access_config()


def test_invalid_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "invalid")

    with pytest.raises(ValidationError):
        get_access_config()


def test_api_key_is_not_exposed(monkeypatch):
    configure_cloud(monkeypatch)

    config = get_access_config()

    assert TEST_API_KEY not in repr(config)
    assert TEST_API_KEY not in str(config)
    assert TEST_API_KEY not in config.model_dump_json()
