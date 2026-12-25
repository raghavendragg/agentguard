from decimal import Decimal

import pytest
from pydantic import ValidationError

from agentguard.monitoring.cost_calculator import (
    PRICED_MODEL,
    CostCalculator,
    CostConfig,
    get_cost_config,
)

# TC01: Local Ollama cost.


def test_local_cost():
    calculator = CostCalculator(CostConfig(mode="local"))

    result = calculator.calculate(
        prompt_tokens=1000000,
        completion_tokens=500000,
    )

    assert result["input_cost"] == Decimal(0)
    assert result["output_cost"] == Decimal(0)
    assert result["total_cost"] == Decimal(0)
    assert result["is_simulated"] is False


# TC02: Simulated cloud cost.


def test_simulated_cost():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    result = calculator.calculate(
        prompt_tokens=1000000,
        completion_tokens=500000,
        model=PRICED_MODEL,
    )

    assert result["input_cost"] == Decimal("0.50")
    assert result["output_cost"] == Decimal("0.75")
    assert result["total_cost"] == Decimal("1.25")
    assert result["is_simulated"] is True


# TC03: Zero token consumption.


def test_zero_tokens():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    result = calculator.calculate(
        prompt_tokens=0,
        completion_tokens=0,
    )

    assert result["total_cost"] == Decimal(0)


# TC04: Invalid token counts.


def test_invalid_token_counts():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    for invalid_value in (-1, True, 1.5, "100", None):
        with pytest.raises(ValueError):
            calculator.calculate(
                prompt_tokens=invalid_value,
                completion_tokens=100,
            )

        with pytest.raises(ValueError):
            calculator.calculate(
                prompt_tokens=100,
                completion_tokens=invalid_value,
            )


# TC05: Custom pricing.


def test_custom_pricing():
    calculator = CostCalculator(
        CostConfig(
            mode="simulated",
            input_price_per_million=Decimal("2.00"),
            output_price_per_million=Decimal("4.00"),
        )
    )

    result = calculator.calculate(
        prompt_tokens=500000,
        completion_tokens=250000,
        model=PRICED_MODEL,
    )

    assert result["input_cost"] == Decimal("1.00")
    assert result["output_cost"] == Decimal("1.00")
    assert result["total_cost"] == Decimal("2.00")


# TC06: Invalid pricing configuration.


def test_invalid_pricing():
    for invalid_price in (
        "-0.50",
        "NaN",
        "Infinity",
    ):
        with pytest.raises(ValidationError):
            CostConfig(input_price_per_million=invalid_price)

        with pytest.raises(ValidationError):
            CostConfig(output_price_per_million=invalid_price)


# TC07: Enrich existing usage records.


def test_enrich_usage():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    records = [
        {
            "model": PRICED_MODEL,
            "prompt_tokens": 1000000,
            "completion_tokens": 500000,
            "total_tokens": 1500000,
        }
    ]

    result = calculator.enrich_usage(records)

    assert len(result) == 1
    assert result[0]["model"] == PRICED_MODEL

    assert result[0]["cost"]["total_cost"] == Decimal("1.25")

    assert "cost" not in records[0]

    assert calculator.enrich_usage([]) == []


# TC08: Environment configuration.


def test_environment_configuration(monkeypatch):
    monkeypatch.setenv(
        "COST_MODE",
        "simulated",
    )

    monkeypatch.setenv(
        "COST_CURRENCY",
        "USD",
    )

    monkeypatch.setenv(
        "COST_INPUT_PRICE_PER_MILLION",
        "2.00",
    )

    monkeypatch.setenv(
        "COST_OUTPUT_PRICE_PER_MILLION",
        "4.00",
    )

    config = get_cost_config()

    assert config.mode == "simulated"
    assert config.currency == "USD"

    assert config.input_price_per_million == Decimal("2.00")

    assert config.output_price_per_million == Decimal("4.00")


@pytest.mark.parametrize(
    "model",
    [
        "ollama_chat/qwen3:1.7b",
        "groq/unknown-model",
        None,
    ],
)
def test_unpriced_model(model):
    calculator = CostCalculator(CostConfig(mode="simulated"))

    result = calculator.calculate(
        prompt_tokens=10000,
        completion_tokens=5000,
        model=model,
    )

    assert result["total_cost"] == Decimal(0)
    assert result["prompt_tokens"] == 0
    assert result["completion_tokens"] == 0


def test_local_mode_with_groq_model():
    calculator = CostCalculator(CostConfig(mode="local"))

    result = calculator.calculate(
        prompt_tokens=10000,
        completion_tokens=5000,
        model=PRICED_MODEL,
    )

    assert result["total_cost"] == Decimal(0)
    assert result["is_simulated"] is False


def test_mixed_model_cost():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    records = [
        {
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 20000,
            "completion_tokens": 10000,
        },
        {
            "model": PRICED_MODEL,
            "prompt_tokens": 10000,
            "completion_tokens": 5000,
        },
        {
            "model": "unknown-model",
            "prompt_tokens": 5000,
            "completion_tokens": 2000,
        },
    ]

    result = calculator.calculate_model_usage(records)

    assert result["prompt_tokens"] == 10000
    assert result["completion_tokens"] == 5000

    assert result["input_cost"] == Decimal("0.005")
    assert result["output_cost"] == Decimal("0.0075")
    assert result["total_cost"] == Decimal("0.0125")


def test_empty_model_usage():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    result = calculator.calculate_model_usage([])

    assert result["prompt_tokens"] == 0
    assert result["completion_tokens"] == 0
    assert result["total_cost"] == Decimal(0)


def test_mixed_agent_model_cost():
    calculator = CostCalculator(CostConfig(mode="simulated"))

    agents = [
        {
            "agent_id": "customer_support",
            "prompt_tokens": 30000,
            "completion_tokens": 15000,
            "total_tokens": 45000,
        },
        {
            "agent_id": "hr_assistant",
            "prompt_tokens": 10000,
            "completion_tokens": 5000,
            "total_tokens": 15000,
        },
        {
            "agent_id": "financial_analyst",
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    ]

    agent_models = [
        {
            "agent_id": "customer_support",
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 20000,
            "completion_tokens": 10000,
        },
        {
            "agent_id": "customer_support",
            "model": PRICED_MODEL,
            "prompt_tokens": 10000,
            "completion_tokens": 5000,
        },
        {
            "agent_id": "hr_assistant",
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 10000,
            "completion_tokens": 5000,
        },
    ]

    results = calculator.enrich_agent_usage(
        agent_records=agents,
        agent_model_records=agent_models,
    )

    assert len(results) == 3

    assert results[0]["total_tokens"] == 45000

    assert results[0]["cost"]["total_cost"] == Decimal("0.0125")

    assert results[1]["cost"]["total_cost"] == Decimal(0)

    assert results[2]["cost"]["total_cost"] == Decimal(0)

    assert "cost" not in agents[0]
