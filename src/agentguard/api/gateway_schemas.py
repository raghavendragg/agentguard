from typing import Literal

from pydantic import BaseModel, Field, field_validator


class GatewayChatRequest(BaseModel):
    agent_id: str = Field(
        min_length=1,
        max_length=100,
    )

    prompt: str = Field(
        min_length=1,
        max_length=4000,
    )

    @field_validator("agent_id", "prompt")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value cannot be empty")

        return value.strip()


class TokenUsage(BaseModel):
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class GatewaySecurityMetadata(BaseModel):
    input_action: Literal["ALLOW", "MASK"]

    injection_risk_score: int

    input_sensitive_entities: int

    output_sensitive_entities: int

    output_action: Literal["ALLOW", "MASK"]


class GatewayChatResponse(BaseModel):
    request_id: str

    agent_id: str

    status: Literal["SUCCESS"]

    model: str

    response: str

    finish_reason: str | None = None

    security: GatewaySecurityMetadata

    usage: TokenUsage

    llm_latency_ms: float

    total_latency_ms: float
