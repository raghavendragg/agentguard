import os
from decimal import Decimal
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

ONE_MILLION = Decimal(1000000)

PRICED_MODEL = "groq/openai/gpt-oss-20b"


class CostConfig(BaseModel):
    """Configuration for usage cost estimation."""

    mode: Literal["local", "simulated"] = "local"

    currency: Literal["USD"] = "USD"

    input_price_per_million: Decimal = Field(
        default=Decimal("0.50"),
        ge=0,
        allow_inf_nan=False,
    )

    output_price_per_million: Decimal = Field(
        default=Decimal("1.50"),
        ge=0,
        allow_inf_nan=False,
    )


def get_cost_config() -> CostConfig:
    """Load cost configuration from environment variables."""

    return CostConfig(
        mode=os.getenv("COST_MODE", "local"),
        currency=os.getenv("COST_CURRENCY", "USD"),
        input_price_per_million=os.getenv(
            "COST_INPUT_PRICE_PER_MILLION",
            "0.50",
        ),
        output_price_per_million=os.getenv(
            "COST_OUTPUT_PRICE_PER_MILLION",
            "1.50",
        ),
    )


class CostCalculator:
    """Calculate model-aware estimated LLM usage costs."""

    def __init__(
        self,
        config: CostConfig | None = None,
    ):
        self.config = config if config is not None else get_cost_config()

    @staticmethod
    def _validate_tokens(value: int) -> None:
        """Validate non-negative integer token counts."""

        if type(value) is not int or value < 0:
            raise ValueError("Token count must be a non-negative integer")

    @staticmethod
    def is_priced_model(model: str | None) -> bool:
        """Check whether a model has configured pricing."""

        return model == PRICED_MODEL

    def _build_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        apply_pricing: bool,
    ) -> dict:
        """Build the existing cost response structure."""

        self._validate_tokens(prompt_tokens)
        self._validate_tokens(completion_tokens)

        is_simulated = self.config.mode == "simulated"

        if is_simulated and apply_pricing:
            input_price = self.config.input_price_per_million
            output_price = self.config.output_price_per_million

        else:
            input_price = Decimal(0)
            output_price = Decimal(0)

        input_cost = Decimal(prompt_tokens) * input_price / ONE_MILLION

        output_cost = Decimal(completion_tokens) * output_price / ONE_MILLION

        return {
            "pricing_mode": self.config.mode,
            "currency": self.config.currency,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "input_price_per_million": input_price,
            "output_price_per_million": output_price,
            "input_cost": input_cost,
            "output_cost": output_cost,
            "total_cost": input_cost + output_cost,
            "is_simulated": is_simulated,
        }

    def calculate(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str | None = None,
    ) -> dict:
        """Calculate estimated cost for a specific model."""

        self._validate_tokens(prompt_tokens)
        self._validate_tokens(completion_tokens)

        is_priced = self.is_priced_model(model)

        if self.config.mode == "simulated" and not is_priced:
            prompt_tokens = 0
            completion_tokens = 0

        return self._build_cost(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            apply_pricing=is_priced,
        )

    def calculate_model_usage(
        self,
        usage_records: list[dict],
    ) -> dict:
        """Aggregate costs across multiple models."""

        prompt_tokens = 0
        completion_tokens = 0

        for record in usage_records:
            input_tokens = record["prompt_tokens"]
            output_tokens = record["completion_tokens"]

            self._validate_tokens(input_tokens)
            self._validate_tokens(output_tokens)

            if self.config.mode == "local" or self.is_priced_model(record.get("model")):
                prompt_tokens += input_tokens
                completion_tokens += output_tokens

        return self._build_cost(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            apply_pricing=True,
        )

    def enrich_usage(
        self,
        usage_records: list[dict],
    ) -> list[dict]:
        """Add model-aware costs to model usage records."""

        enriched_records = []

        for record in usage_records:
            cost = self.calculate(
                prompt_tokens=record["prompt_tokens"],
                completion_tokens=record["completion_tokens"],
                model=record.get("model"),
            )

            enriched_records.append(
                {
                    **record,
                    "cost": cost,
                }
            )

        return enriched_records

    def enrich_agent_usage(
        self,
        agent_records: list[dict],
        agent_model_records: list[dict],
    ) -> list[dict]:
        """Add model-aware costs to agent usage records."""

        models_by_agent = {}

        for record in agent_model_records:
            agent_id = record["agent_id"]

            models_by_agent.setdefault(
                agent_id,
                [],
            ).append(record)

        enriched_records = []

        for record in agent_records:
            if self.config.mode == "local":
                cost = self.calculate(
                    prompt_tokens=record["prompt_tokens"],
                    completion_tokens=record["completion_tokens"],
                )

            else:
                cost = self.calculate_model_usage(
                    models_by_agent.get(
                        record["agent_id"],
                        [],
                    )
                )

            enriched_records.append(
                {
                    **record,
                    "cost": cost,
                }
            )

        return enriched_records
