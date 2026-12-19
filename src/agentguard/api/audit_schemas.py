from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_id: UUID
    request_id: UUID
    created_at: datetime

    agent_id: str | None
    event_type: str
    status: str

    model: str | None

    input_action: str | None
    output_action: str | None

    injection_risk_score: int | None

    input_sensitive_entities: int | None
    output_sensitive_entities: int | None

    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None

    llm_latency_ms: float | None
    total_latency_ms: float | None

    http_status: int
    error_code: str | None


class AuditEventsResponse(BaseModel):
    items: list[AuditEventResponse]

    total: int

    limit: int
    offset: int

    has_more: bool


class RequestAuditResponse(BaseModel):
    request_id: UUID

    items: list[AuditEventResponse]

    limit: int
    offset: int

    has_more: bool
