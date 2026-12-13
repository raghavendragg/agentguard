import os
from decimal import Decimal
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field


load_dotenv()

ONE_MILLION = Decimal("1000000")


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
        mode=os.getenv(
            "COST_MODE",
            "local",
        ),
        currency=os.getenv(
            "COST_CURRENCY",
            "USD",
        ),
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
    """Calculate estimated LLM usage costs."""

    def __init__(
        self,
        config: CostConfig | None = None,
    ):
        self.config = config if config is not None else get_cost_config()

    @staticmethod
    def _validate_tokens(
        value: int,
    ) -> None:
        """Validate non-negative integer token counts."""

        if type(value) is not int or value < 0:
            raise ValueError("Token count must be a non-negative integer")

    def calculate(
        self,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> dict:
        """Calculate cost from recorded token consumption."""

        self._validate_tokens(prompt_tokens)
        self._validate_tokens(completion_tokens)

        if self.config.mode == "local":
            input_price = Decimal("0")
            output_price = Decimal("0")

        else:
            input_price = self.config.input_price_per_million

            output_price = self.config.output_price_per_million

        input_cost = Decimal(prompt_tokens) * input_price / ONE_MILLION

        output_cost = Decimal(completion_tokens) * output_price / ONE_MILLION

        total_cost = input_cost + output_cost

        return {
            "pricing_mode": self.config.mode,
            "currency": self.config.currency,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "input_price_per_million": input_price,
            "output_price_per_million": output_price,
            "input_cost": input_cost,
            "output_cost": output_cost,
            "total_cost": total_cost,
            "is_simulated": (self.config.mode == "simulated"),
        }

    def enrich_usage(
        self,
        usage_records: list[dict],
    ) -> list[dict]:
        """Add estimated cost to existing usage records."""

        enriched_records = []

        for record in usage_records:
            cost = self.calculate(
                prompt_tokens=record["prompt_tokens"],
                completion_tokens=record["completion_tokens"],
            )

            enriched_records.append(
                {
                    **record,
                    "cost": cost,
                }
            )

        return enriched_records
