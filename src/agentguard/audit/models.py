from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Double,
    Index,
    Integer,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from agentguard.database.base import Base


class AuditEvent(Base):
    """Persistent audit event for AgentGaurd."""

    __tablename__ = "audit_events"

    __table_args__ = (
        CheckConstraint(
            "status IN ('SUCCESS', 'REJECTED', 'FAILED')",
            name="ck_audit_events_status",
        ),
        CheckConstraint(
            "input_action IN ('ALLOW', 'MASK', 'FLAG', 'BLOCK')",
            name="ck_audit_events_input_action",
        ),
        CheckConstraint(
            "output_action IN ('ALLOW', 'MASK')",
            name="ck_audit_events_output_action",
        ),
        CheckConstraint(
            "injection_risk_score BETWEEN 0 AND 100",
            name="ck_audit_events_risk_score",
        ),
        CheckConstraint(
            "input_sensitive_entities >= 0",
            name="ck_audit_events_input_entities",
        ),
        CheckConstraint(
            "output_sensitive_entities >= 0",
            name="ck_audit_events_output_entities",
        ),
        CheckConstraint(
            "prompt_tokens >= 0",
            name="ck_audit_events_prompt_tokens",
        ),
        CheckConstraint(
            "completion_tokens >= 0",
            name="ck_audit_events_completion_tokens",
        ),
        CheckConstraint(
            "total_tokens >= 0",
            name="ck_audit_events_total_tokens",
        ),
        CheckConstraint(
            "llm_latency_ms >= 0",
            name="ck_audit_events_llm_latency",
        ),
        CheckConstraint(
            "total_latency_ms >= 0",
            name="ck_audit_events_total_latency",
        ),
        CheckConstraint(
            "http_status BETWEEN 100 AND 599",
            name="ck_audit_events_http_status",
        ),
        Index(
            "ix_audit_events_request_id",
            "request_id",
        ),
        Index(
            "ix_audit_events_created_at",
            "created_at",
        ),
        Index(
            "ix_audit_events_agent_created_at",
            "agent_id",
            "created_at",
        ),
        Index(
            "ix_audit_events_status_created_at",
            "status",
            "created_at",
        ),
        {"schema": "agentguard_audit"},
    )

    # ==========================================
    # Event identification
    # ==========================================

    event_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    request_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    agent_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # ==========================================
    # Event classification
    # ==========================================

    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    model: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    # ==========================================
    # Security metadata
    # ==========================================

    input_action: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    output_action: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    injection_risk_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    input_sensitive_entities: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    output_sensitive_entities: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # ==========================================
    # LLM usage metrics
    # ==========================================

    prompt_tokens: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    completion_tokens: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    total_tokens: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # ==========================================
    # Performance metrics
    # ==========================================

    llm_latency_ms: Mapped[float | None] = mapped_column(
        Double,
        nullable=True,
    )

    total_latency_ms: Mapped[float | None] = mapped_column(
        Double,
        nullable=True,
    )

    # ==========================================
    # Request outcome
    # ==========================================

    http_status: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    error_code: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
