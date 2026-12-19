from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from pydantic import ValidationError

from agentguard.audit.enums import AuditStatus
from agentguard.audit.exceptions import (
    AuditPersistenceError,
    AuditValidationError,
)
from agentguard.audit.schemas import AuditEventCreate
from agentguard.audit.audit_service import AuditService


MODEL = "ollama_chat/qwen3:1.7b"


@pytest.fixture
def event_payload():
    return {
        "request_id": uuid4(),
        "agent_id": "customer_support",
        "status": "SUCCESS",
        "model": MODEL,
        "input_action": "ALLOW",
        "output_action": "ALLOW",
        "injection_risk_score": 0,
        "prompt_tokens": 24,
        "completion_tokens": 52,
        "total_tokens": 76,
        "http_status": 200,
    }


@pytest.fixture
def event_data(event_payload):
    return AuditEventCreate(**event_payload)


@pytest.fixture
def mock_session():
    session = MagicMock()
    session.__enter__.return_value = session
    return session


@pytest.fixture
def service(mock_session):
    factory = MagicMock(return_value=mock_session)

    return AuditService(
        session_factory=factory
    )


@pytest.fixture(autouse=True)
def mock_llm_config():
    with patch(
        "agentguard.audit.audit_service.get_llm_config"
    ) as mock_config:
        mock_config.return_value.model = MODEL
        yield mock_config


# ==========================================
# Schema validation tests
# ==========================================


def test_valid_success_event(event_data):
    assert event_data.status == AuditStatus.SUCCESS
    assert event_data.total_tokens == 76


def test_valid_rejected_event():
    event = AuditEventCreate(
        request_id=uuid4(),
        agent_id="customer_support",
        status="REJECTED",
        input_action="BLOCK",
        injection_risk_score=80,
        http_status=403,
        error_code="PROMPT_REJECTED",
    )

    assert event.status == AuditStatus.REJECTED
    assert event.total_tokens is None


def test_valid_failed_event():
    event = AuditEventCreate(
        request_id=uuid4(),
        agent_id="hr_assistant",
        status="FAILED",
        input_action="ALLOW",
        http_status=504,
        error_code="LLM_TIMEOUT",
    )

    assert event.status == AuditStatus.FAILED


def test_invalid_success_http_status(event_payload):
    event_payload["http_status"] = 403

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_success_with_error_code(event_payload):
    event_payload["error_code"] = "INTERNAL_ERROR"

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_success_with_block_action(event_payload):
    event_payload["input_action"] = "BLOCK"

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_rejected_event_with_tokens():
    with pytest.raises(ValidationError):
        AuditEventCreate(
            request_id=uuid4(),
            status="REJECTED",
            input_action="BLOCK",
            http_status=403,
            error_code="PROMPT_REJECTED",
            total_tokens=100,
        )


def test_failed_event_without_error_code():
    with pytest.raises(ValidationError):
        AuditEventCreate(
            request_id=uuid4(),
            status="FAILED",
            http_status=500,
        )


def test_error_code_status_mismatch():
    with pytest.raises(ValidationError):
        AuditEventCreate(
            request_id=uuid4(),
            status="FAILED",
            http_status=500,
            error_code="LLM_TIMEOUT",
        )


def test_invalid_risk_score(event_payload):
    event_payload["injection_risk_score"] = 150

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_negative_token_count(event_payload):
    event_payload["total_tokens"] = -1

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_non_finite_latency(event_payload):
    event_payload["llm_latency_ms"] = float("inf")

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_raw_prompt_field_rejected(event_payload):
    event_payload["prompt"] = "Sensitive test content"

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_raw_response_field_rejected(event_payload):
    event_payload["response"] = "Sensitive test content"

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_unregistered_agent_rejected(event_payload):
    event_payload["agent_id"] = "demo@example.com"

    with pytest.raises(ValidationError):
        AuditEventCreate(**event_payload)


def test_arbitrary_error_code_rejected():
    with pytest.raises(ValidationError):
        AuditEventCreate(
            request_id=uuid4(),
            status="FAILED",
            http_status=500,
            error_code="Unexpected raw exception",
        )


# ==========================================
# Service operation tests
# ==========================================


def test_record_event_success(
    service,
    mock_session,
    event_data,
):
    event_id = uuid4()

    with patch(
        "agentguard.audit.audit_service.AuditRepository"
    ) as mock_repository:
        repository = mock_repository.return_value

        repository.create_event.return_value.event_id = (
            event_id
        )

        result = service.record_event(event_data)

        assert result == event_id

        repository.create_event.assert_called_once()

        mock_session.commit.assert_called_once()
        mock_session.rollback.assert_not_called()


def test_record_event_repository_failure(
    service,
    mock_session,
    event_data,
):
    with patch(
        "agentguard.audit.audit_service.AuditRepository"
    ) as mock_repository:
        mock_repository.return_value.create_event.side_effect = (
            RuntimeError("Database operation failed")
        )

        with pytest.raises(AuditPersistenceError):
            service.record_event(event_data)

        mock_session.rollback.assert_called_once()
        mock_session.commit.assert_not_called()


def test_record_event_commit_failure(
    service,
    mock_session,
    event_data,
):
    mock_session.commit.side_effect = RuntimeError(
        "Commit failed"
    )

    with patch(
        "agentguard.audit.audit_service.AuditRepository"
    ):
        with pytest.raises(AuditPersistenceError):
            service.record_event(event_data)

    mock_session.rollback.assert_called_once()


def test_session_factory_failure(event_data):
    factory = MagicMock(
        side_effect=RuntimeError("Database unavailable")
    )

    service = AuditService(session_factory=factory)

    with pytest.raises(AuditPersistenceError):
        service.record_event(event_data)


def test_unapproved_model_rejected(
    service,
    event_payload,
    mock_session,
):
    event_payload["model"] = "unapproved-model"

    event = AuditEventCreate(**event_payload)

    with pytest.raises(AuditValidationError):
        service.record_event(event)

    mock_session.commit.assert_not_called()


def test_persistence_error_does_not_expose_details(
    service,
    event_data,
    caplog,
):
    sensitive_message = "demo@example.com"

    with patch(
        "agentguard.audit.audit_service.AuditRepository"
    ) as mock_repository:
        mock_repository.return_value.create_event.side_effect = (
            RuntimeError(sensitive_message)
        )

        with pytest.raises(AuditPersistenceError) as exc:
            service.record_event(event_data)

        assert sensitive_message not in str(exc.value)
        assert sensitive_message not in caplog.text