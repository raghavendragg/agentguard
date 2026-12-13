from uuid import uuid4

from sqlalchemy import CheckConstraint

from agentguard.audit.enums import (
    AuditEventType,
    AuditStatus,
    InputAction,
    OutputAction,
)
from agentguard.audit.models import AuditEvent
from agentguard.database.base import Base


def test_audit_table_name():
    assert AuditEvent.__tablename__ == "audit_events"


def test_audit_table_schema():
    assert AuditEvent.__table__.schema == "agentguard_audit"


def test_audit_model_registered():
    assert "agentguard_audit.audit_events" in Base.metadata.tables


def test_audit_column_count():
    assert len(AuditEvent.__table__.columns) == 19


def test_audit_primary_key():
    primary_keys = [
        column.name
        for column in AuditEvent.__table__.primary_key.columns
    ]

    assert primary_keys == ["event_id"]


def test_required_audit_columns():
    required_columns = {
        "event_id",
        "request_id",
        "created_at",
        "event_type",
        "status",
        "http_status",
    }

    actual_columns = {
        column.name
        for column in AuditEvent.__table__.columns
        if not column.nullable
    }

    assert actual_columns == required_columns


def test_nullable_usage_columns():
    columns = AuditEvent.__table__.columns

    assert columns["prompt_tokens"].nullable is True
    assert columns["completion_tokens"].nullable is True
    assert columns["total_tokens"].nullable is True
    assert columns["llm_latency_ms"].nullable is True


def test_audit_indexes():
    indexes = {
        index.name
        for index in AuditEvent.__table__.indexes
    }

    assert indexes == {
        "ix_audit_events_request_id",
        "ix_audit_events_created_at",
        "ix_audit_events_agent_created_at",
        "ix_audit_events_status_created_at",
    }


def test_audit_check_constraints():
    constraints = {
        constraint.name
        for constraint in AuditEvent.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert len(constraints) == 12
    assert "ck_audit_events_status" in constraints
    assert "ck_audit_events_risk_score" in constraints
    assert "ck_audit_events_http_status" in constraints


def test_successful_audit_event():
    request_id = uuid4()

    event = AuditEvent(
        request_id=request_id,
        agent_id="customer_support",
        event_type=AuditEventType.GATEWAY_CHAT,
        status=AuditStatus.SUCCESS,
        model="ollama_chat/qwen3:1.7b",
        input_action=InputAction.ALLOW,
        output_action=OutputAction.ALLOW,
        injection_risk_score=0,
        prompt_tokens=24,
        completion_tokens=52,
        total_tokens=76,
        http_status=200,
    )

    assert event.request_id == request_id
    assert event.status == "SUCCESS"
    assert event.total_tokens == 76
    assert event.http_status == 200


def test_rejected_audit_event():
    event = AuditEvent(
        request_id=uuid4(),
        agent_id="customer_support",
        event_type=AuditEventType.GATEWAY_CHAT,
        status=AuditStatus.REJECTED,
        input_action=InputAction.BLOCK,
        injection_risk_score=80,
        http_status=403,
        error_code="PROMPT_REJECTED",
    )

    assert event.status == "REJECTED"
    assert event.input_action == "BLOCK"
    assert event.total_tokens is None
    assert event.model is None
    assert event.error_code == "PROMPT_REJECTED"


def test_failed_audit_event():
    event = AuditEvent(
        request_id=uuid4(),
        agent_id="hr_assistant",
        event_type=AuditEventType.GATEWAY_CHAT,
        status=AuditStatus.FAILED,
        input_action=InputAction.ALLOW,
        http_status=504,
        error_code="LLM_TIMEOUT",
    )

    assert event.status == "FAILED"
    assert event.http_status == 504
    assert event.error_code == "LLM_TIMEOUT"


def test_no_raw_sensitive_data_columns():
    columns = set(AuditEvent.__table__.columns.keys())

    prohibited_columns = {
        "prompt",
        "raw_prompt",
        "sanitized_prompt",
        "response",
        "raw_response",
        "password",
        "api_key",
        "secret",
        "pii_values",
    }

    assert columns.isdisjoint(prohibited_columns)