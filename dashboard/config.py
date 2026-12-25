"""AgentGaurd dashboard configuration."""

import os
from urllib.parse import urlsplit

from dotenv import load_dotenv

load_dotenv(override=False)


APP_NAME = "AgentGaurd"

APP_VERSION = "0.1.0"

APP_DESCRIPTION = "AI Agent Security & Governance Platform"

APP_ENV = os.getenv("APP_ENV", "local")

API_BASE_URL = os.getenv(
    "DASHBOARD_API_BASE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

API_KEY = os.getenv("DASHBOARD_API_KEY") or None

API_TIMEOUT = float(
    os.getenv(
        "DASHBOARD_API_TIMEOUT",
        "10",
    )
)

GATEWAY_TIMEOUT = float(
    os.getenv(
        "DASHBOARD_GATEWAY_TIMEOUT",
        "150",
    )
)

AGENTS = [
    "customer_support",
    "financial_analyst",
    "hr_assistant",
]


def validate_dashboard_configuration(
    app_env: str,
    base_url: str,
    api_key: str | None,
) -> None:
    """Validate dashboard-to-backend access settings."""

    if app_env not in {"local", "cloud"}:
        raise ValueError("Invalid dashboard application environment")

    if app_env == "cloud" and not api_key:
        raise ValueError("Dashboard API key is required in cloud mode")

    if api_key is not None:
        if not 32 <= len(api_key) <= 256:
            raise ValueError("Invalid dashboard API key configuration")

        if not api_key.isascii() or not all(
            33 <= ord(character) <= 126 for character in api_key
        ):
            raise ValueError("Invalid dashboard API key configuration")

    try:
        parsed = urlsplit(base_url)
    except ValueError:
        raise ValueError("Invalid backend URL configuration") from None

    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.path not in {"", "/"}
    ):
        raise ValueError("Invalid backend URL configuration")

    is_loopback = parsed.hostname in {
        "localhost",
        "127.0.0.1",
        "::1",
    }

    if (
        parsed.scheme != "https"
        and not is_loopback
        and (app_env == "cloud" or api_key is not None)
    ):
        raise ValueError("HTTPS is required for remote authenticated backends")


validate_dashboard_configuration(
    app_env=APP_ENV,
    base_url=API_BASE_URL,
    api_key=API_KEY,
)
