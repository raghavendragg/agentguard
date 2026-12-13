from datetime import datetime

from pydantic import (
    AwareDatetime,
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


class AuditFilters(BaseModel):
    """Filters for querying audit events."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    agent_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    event_type: AuditEventType | None = None

    status: AuditStatus | None = None

    input_action: InputAction | None = None

    output_action: OutputAction | None = None

    start_time: AwareDatetime | None = None

    end_time: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_time_range(self) -> "AuditFilters":
        """Ensure the requested time range is valid."""

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.start_time >= self.end_time
        ):
            raise ValueError("start_time must be earlier than end_time")

        return self


class AuditPagination(BaseModel):
    """Pagination configuration for audit queries."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    limit: int = Field(
        default=50,
        ge=1,
        le=100,
    )

    offset: int = Field(
        default=0,
        ge=0,
    )
