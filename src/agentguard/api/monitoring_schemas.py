from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class CostResponse(BaseModel):
    pricing_mode: Literal["local", "simulated"]
    currency: Literal["USD"]

    prompt_tokens: int
    completion_tokens: int

    input_price_per_million: Decimal
    output_price_per_million: Decimal

    input_cost: Decimal
    output_cost: Decimal
    total_cost: Decimal

    is_simulated: bool


class UsageSummary(BaseModel):
    total_requests: int
    successful_requests: int
    rejected_requests: int
    failed_requests: int

    total_prompt_tokens: int
    total_completion_tokens: int
    total_tokens: int

    requests_with_token_usage: int

    avg_llm_latency_ms: float
    avg_gateway_latency_ms: float


class SecuritySummary(BaseModel):
    blocked_requests: int
    flagged_requests: int

    masked_input_requests: int
    masked_output_requests: int

    rejected_prompts: int
    unauthorized_agent_requests: int

    input_sensitive_entities: int
    output_sensitive_entities: int


class MonitoringSummaryResponse(BaseModel):
    usage: UsageSummary
    security: SecuritySummary
    cost: CostResponse


class AgentUsageResponse(BaseModel):
    agent_id: str

    total_requests: int
    successful_requests: int
    rejected_requests: int
    failed_requests: int

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    avg_llm_latency_ms: float

    cost: CostResponse


class ModelUsageResponse(BaseModel):
    model: str

    total_requests: int
    successful_requests: int
    failed_requests: int

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    avg_llm_latency_ms: float

    cost: CostResponse


class DailyTrendResponse(BaseModel):
    usage_date: date

    total_requests: int
    successful_requests: int
    rejected_requests: int
    failed_requests: int

    total_tokens: int
