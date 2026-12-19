import os

from dotenv import load_dotenv


load_dotenv()


APP_NAME = "AgentGaurd"

APP_VERSION = "0.1.0-dev"

APP_DESCRIPTION = "AI Agent Security & Governance Platform"

API_BASE_URL = os.getenv(
    "DASHBOARD_API_BASE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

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
