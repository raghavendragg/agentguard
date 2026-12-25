"""Centralized application access security configuration."""

import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    model_validator,
)


class AccessConfig(BaseModel):
    """Environment-specific application access settings."""

    model_config = ConfigDict(
        hide_input_in_errors=True,
        frozen=True,
    )

    app_env: Literal["local", "cloud"] = "local"

    auth_enabled: bool = False

    api_key: SecretStr | None = None

    max_body_bytes: int = Field(
        default=16384,
        ge=1024,
        le=1048576,
    )

    docs_enabled: bool = True

    rate_limit_enabled: bool = False

    rate_limit_requests: int = Field(
        default=5,
        ge=1,
        le=1000,
    )

    rate_limit_window_seconds: int = Field(
        default=60,
        ge=1,
        le=3600,
    )

    @model_validator(mode="after")
    def validate_access_configuration(self):
        """Enforce mandatory cloud security settings."""

        if self.app_env == "cloud":
            if not self.auth_enabled:
                raise ValueError("API authentication is mandatory in cloud mode")

            if self.docs_enabled:
                raise ValueError("API documentation must be disabled in cloud mode")

            if not self.rate_limit_enabled:
                raise ValueError("Gateway rate limiting is mandatory in cloud mode")

        if self.auth_enabled:
            if self.api_key is None:
                raise ValueError("AGENTGUARD_API_KEY is required")

            key = self.api_key.get_secret_value()

            if len(key) < 32 or len(key) > 256:
                raise ValueError("API key must contain 32 to 256 characters")

            if not key.isascii() or not all(
                33 <= ord(character) <= 126 for character in key
            ):
                raise ValueError(
                    "API key must contain printable ASCII characters without whitespace"
                )

        return self


def get_access_config() -> AccessConfig:
    """Load access settings from environment variables."""

    load_dotenv(override=False)

    app_env = os.getenv("APP_ENV", "local")
    is_cloud = app_env == "cloud"

    return AccessConfig(
        app_env=app_env,
        auth_enabled=os.getenv(
            "API_AUTH_ENABLED",
            "true" if is_cloud else "false",
        ),
        api_key=os.getenv("AGENTGUARD_API_KEY") or None,
        max_body_bytes=os.getenv(
            "API_MAX_BODY_BYTES",
            "16384",
        ),
        docs_enabled=os.getenv(
            "API_DOCS_ENABLED",
            "false" if is_cloud else "true",
        ),
        rate_limit_enabled=os.getenv(
            "GATEWAY_RATE_LIMIT_ENABLED",
            "true" if is_cloud else "false",
        ),
        rate_limit_requests=os.getenv(
            "GATEWAY_RATE_LIMIT_REQUESTS",
            "5",
        ),
        rate_limit_window_seconds=os.getenv(
            "GATEWAY_RATE_LIMIT_WINDOW_SECONDS",
            "60",
        ),
    )
