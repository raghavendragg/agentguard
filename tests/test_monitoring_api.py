from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from agentguard.database.connection import get_db
from agentguard.main import app

client = TestClient(app)

BASE_URL = "/api/v1/monitoring"

SERVICE_PATH = "agentguard.api.monitoring_routes.UsageMonitoringService"


@pytest.fixture
def dependencies(monkeypatch):

    session = MagicMock()

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setenv("COST_MODE", "local")
    monkeypatch.setenv("COST_CURRENCY", "USD")
    monkeypatch.setenv("COST_INPUT_PRICE_PER_MILLION", "0.50")
    monkeypatch.setenv("COST_OUTPUT_PRICE_PER_MILLION", "1.50")

    try:
        with patch(SERVICE_PATH) as service_class:
            service = service_class.return_value

            service.get_summary.return_value = {
                "total_requests": 10,
                "successful_requests": 7,
                "rejected_requests": 2,
                "failed_requests": 1,
                "total_prompt_tokens": 200,
                "total_completion_tokens": 300,
                "total_tokens": 500,
                "requests_with_token_usage": 7,
                "avg_llm_latency_ms": 1000.0,
                "avg_gateway_latency_ms": 800.0,
            }

            service.get_security_summary.return_value = {
                "blocked_requests": 1,
                "flagged_requests": 1,
                "masked_input_requests": 2,
                "masked_output_requests": 1,
                "rejected_prompts": 2,
                "unauthorized_agent_requests": 0,
                "input_sensitive_entities": 3,
                "output_sensitive_entities": 1,
            }

            service.get_agent_usage.return_value = [
                {
                    "agent_id": "customer_support",
                    "total_requests": 10,
                    "successful_requests": 7,
                    "rejected_requests": 2,
                    "failed_requests": 1,
                    "prompt_tokens": 200,
                    "completion_tokens": 300,
                    "total_tokens": 500,
                    "avg_llm_latency_ms": 1000.0,
                }
            ]

            service.get_model_usage.return_value = [
                {
                    "model": "ollama_chat/qwen3:1.7b",
                    "total_requests": 8,
                    "successful_requests": 7,
                    "failed_requests": 1,
                    "prompt_tokens": 200,
                    "completion_tokens": 300,
                    "total_tokens": 500,
                    "avg_llm_latency_ms": 1000.0,
                }
            ]

            service.get_daily_trends.return_value = [
                {
                    "usage_date": "2026-12-13",
                    "total_requests": 10,
                    "successful_requests": 7,
                    "rejected_requests": 2,
                    "failed_requests": 1,
                    "total_tokens": 500,
                }
            ]

            yield service

    finally:
        app.dependency_overrides.pop(get_db, None)


# TC01: Overall monitoring summary.


def test_monitoring_summary(dependencies):

    response = client.get(f"{BASE_URL}/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["usage"]["total_requests"] == 10
    assert data["usage"]["total_tokens"] == 500

    assert data["security"]["blocked_requests"] == 1

    assert data["cost"]["pricing_mode"] == "local"

    assert Decimal(data["cost"]["total_cost"]) == Decimal(0)

    dependencies.get_summary.assert_called_once()
    dependencies.get_security_summary.assert_called_once()


# TC02: Agent-level monitoring.


def test_agent_usage(dependencies):

    response = client.get(f"{BASE_URL}/agents")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1

    assert data[0]["agent_id"] == "customer_support"

    assert data[0]["total_tokens"] == 500
    assert "cost" in data[0]

    dependencies.get_agent_usage.assert_called_once()


# TC03: Model-level monitoring.


def test_model_usage(dependencies):

    response = client.get(f"{BASE_URL}/models")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1

    assert data[0]["model"] == "ollama_chat/qwen3:1.7b"

    assert data[0]["total_tokens"] == 500
    assert "cost" in data[0]

    dependencies.get_model_usage.assert_called_once()


# TC04: Daily trends.


def test_daily_trends(dependencies):

    response = client.get(f"{BASE_URL}/trends?days=30")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["total_requests"] == 10

    dependencies.get_daily_trends.assert_called_once_with(days=30)


# TC05: Invalid date range.


def test_invalid_days(dependencies):

    for days in (0, -1, 91, "invalid"):
        response = client.get(
            f"{BASE_URL}/trends",
            params={"days": days},
        )

        assert response.status_code == 422

    dependencies.get_daily_trends.assert_not_called()


# TC06: Empty usage records.


def test_empty_usage(dependencies):

    dependencies.get_agent_usage.return_value = []
    dependencies.get_model_usage.return_value = []
    dependencies.get_daily_trends.return_value = []

    for endpoint in ("agents", "models", "trends"):
        response = client.get(f"{BASE_URL}/{endpoint}")

        assert response.status_code == 200
        assert response.json() == []


# TC07: Database query failure.


def test_database_failure(dependencies):

    dependencies.get_summary.side_effect = SQLAlchemyError(
        "Internal database connection details"
    )

    response = client.get(f"{BASE_URL}/summary")

    assert response.status_code == 503

    assert response.json()["detail"]["code"] == "MONITORING_UNAVAILABLE"

    assert "Internal database connection details" not in response.text


# TC08: Simulated cost estimation.


def test_simulated_cost(
    dependencies,
    monkeypatch,
):
    monkeypatch.setenv("COST_MODE", "simulated")

    dependencies.get_model_usage.return_value = [
        {
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 100,
            "completion_tokens": 100,
        },
        {
            "model": "groq/openai/gpt-oss-20b",
            "prompt_tokens": 100,
            "completion_tokens": 200,
        },
    ]

    response = client.get(f"{BASE_URL}/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["usage"]["total_tokens"] == 500

    cost = data["cost"]

    assert cost["is_simulated"] is True
    assert cost["pricing_mode"] == "simulated"

    assert cost["prompt_tokens"] == 100
    assert cost["completion_tokens"] == 200

    assert Decimal(cost["input_cost"]) == Decimal("0.000050")
    assert Decimal(cost["output_cost"]) == Decimal("0.000300")
    assert Decimal(cost["total_cost"]) == Decimal("0.000350")

    dependencies.get_model_usage.assert_called_once()


def test_simulated_agent_usage(
    dependencies,
    monkeypatch,
):
    monkeypatch.setenv("COST_MODE", "simulated")

    dependencies.get_agent_model_usage.return_value = [
        {
            "agent_id": "customer_support",
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 100,
            "completion_tokens": 100,
        },
        {
            "agent_id": "customer_support",
            "model": "groq/openai/gpt-oss-20b",
            "prompt_tokens": 100,
            "completion_tokens": 200,
        },
    ]

    response = client.get(f"{BASE_URL}/agents")

    assert response.status_code == 200

    data = response.json()[0]

    assert data["total_tokens"] == 500

    assert data["cost"]["prompt_tokens"] == 100
    assert data["cost"]["completion_tokens"] == 200

    assert Decimal(data["cost"]["total_cost"]) == Decimal("0.000350")

    dependencies.get_agent_model_usage.assert_called_once()


def test_simulated_model_usage(
    dependencies,
    monkeypatch,
):
    monkeypatch.setenv("COST_MODE", "simulated")

    base_record = {
        "total_requests": 1,
        "successful_requests": 1,
        "failed_requests": 0,
        "prompt_tokens": 100,
        "completion_tokens": 200,
        "total_tokens": 300,
        "avg_llm_latency_ms": 500.0,
    }

    dependencies.get_model_usage.return_value = [
        {
            **base_record,
            "model": "ollama_chat/qwen3:1.7b",
        },
        {
            **base_record,
            "model": "groq/openai/gpt-oss-20b",
        },
        {
            **base_record,
            "model": "unknown-model",
        },
    ]

    response = client.get(f"{BASE_URL}/models")

    assert response.status_code == 200

    records = {record["model"]: record for record in response.json()}

    assert Decimal(records["ollama_chat/qwen3:1.7b"]["cost"]["total_cost"]) == Decimal(
        0
    )

    assert Decimal(records["groq/openai/gpt-oss-20b"]["cost"]["total_cost"]) == Decimal(
        "0.000350"
    )

    assert Decimal(records["unknown-model"]["cost"]["total_cost"]) == Decimal(0)


def test_simulated_cost_database_failure(
    dependencies,
    monkeypatch,
):
    monkeypatch.setenv("COST_MODE", "simulated")

    dependencies.get_model_usage.side_effect = SQLAlchemyError(
        "Internal database details"
    )

    response = client.get(f"{BASE_URL}/summary")

    assert response.status_code == 503

    assert response.json()["detail"]["code"] == ("MONITORING_UNAVAILABLE")

    assert "Internal database details" not in response.text
