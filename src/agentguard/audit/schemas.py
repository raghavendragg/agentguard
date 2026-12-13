
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from agentguard.audit.enums import (
    AuditEventType,
    AuditStatus,
    InputAction,
    OutputAction,
)
from agentguard.core.agent_registry import AgentID
from agentguard.core.error_codes import (
    GatewayErrorCode,
    get_error_definition,
)


# Backward compatibility with existing audit components.
AuditErrorCode = GatewayErrorCode


class AuditEventCreate(BaseModel):
    """Validated metadata for creating an audit event."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        allow_inf_nan=False,
    )

    request_id: UUID

    agent_id: AgentID | None = None

    event_type: AuditEventType = AuditEventType.GATEWAY_CHAT

    status: AuditStatus

    model: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    input_action: InputAction | None = None
    output_action: OutputAction | None = None

    injection_risk_score: int | None = Field(
        default=None,
        ge=0,
        le=100,
    )

    input_sensitive_entities: int | None = Field(
        default=None,
        ge=0,
    )

    output_sensitive_entities: int | None = Field(
        default=None,
        ge=0,
    )

    prompt_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    completion_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    total_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    llm_latency_ms: float | None = Field(
        default=None,
        ge=0,
    )

    total_latency_ms: float | None = Field(
        default=None,
        ge=0,
    )

    http_status: int = Field(
        ge=100,
        le=599,
    )

    error_code: AuditErrorCode | None = None

    @model_validator(mode="after")
    def validate_event(self) -> "AuditEventCreate":
        """Validate consistency between event attributes."""

        # ==========================================
        # Successful event validation
        # ==========================================

        if self.status == AuditStatus.SUCCESS:
            if self.http_status != 200:
                raise ValueError(
                    "Successful events require HTTP 200"
                )

            if self.error_code is not None:
                raise ValueError(
                    "Successful events cannot have an error code"
                )

            if self.agent_id is None or self.model is None:
                raise ValueError(
                    "Successful events require agent and model"
                )

            if self.input_action not in {
                InputAction.ALLOW,
                InputAction.MASK,
            }:
                raise ValueError(
                    "Invalid successful input action"
                )

            if self.output_action not in {
                OutputAction.ALLOW,
                OutputAction.MASK,
            }:
                raise ValueError(
                    "Invalid successful output action"
                )

        # ==========================================
        # Non-success event validation
        # ==========================================

        else:
            if self.error_code is None:
                raise ValueError(
                    "Non-success events require an error code"
                )

            expected_status = get_error_definition(
                self.error_code
            ).http_status

            if self.http_status != expected_status:
                raise ValueError(
                    "HTTP status does not match error code"
                )

        # ==========================================
        # Rejected event validation
        # ==========================================

        if self.status == AuditStatus.REJECTED:
            if self.http_status != 403:
                raise ValueError(
                    "Rejected events require HTTP 403"
                )

            if self.output_action is not None:
                raise ValueError(
                    "Rejected events cannot have output actions"
                )

            usage_fields = (
                self.prompt_tokens,
                self.completion_tokens,
                self.total_tokens,
                self.llm_latency_ms,
                self.output_sensitive_entities,
                self.model,
            )

            if any(
                value is not None
                for value in usage_fields
            ):
                raise ValueError(
                    "Rejected events cannot have LLM metadata"
                )

            if self.error_code == AuditErrorCode.PROMPT_REJECTED:
                if self.input_action not in {
                    InputAction.FLAG,
                    InputAction.BLOCK,
                }:
                    raise ValueError(
                        "Prompt rejection requires FLAG or BLOCK"
                    )

            if (
                self.error_code
                == AuditErrorCode.UNAUTHORIZED_AGENT
                and self.agent_id is not None
            ):
                raise ValueError(
                    "Unauthorized agent identifiers must not be stored"
                )

        # ==========================================
        # Failed event validation
        # ==========================================

        if self.status == AuditStatus.FAILED:
            if not 500 <= self.http_status <= 599:
                raise ValueError(
                    "Failed events require a server error status"
                )

        return self
