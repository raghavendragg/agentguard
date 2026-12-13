from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from agentguard.audit.enums import (
    InputAction,
    OutputAction,
)
from agentguard.audit.exceptions import (
    AuditPersistenceError,
    AuditValidationError,
)
from agentguard.core.error_codes import GatewayErrorCode
from agentguard.llm.gateway_audit import GatewayAuditAdapter
from agentguard.llm.request_context import GatewayRequestContext


@pytest.fixture
def audit_service():
    service = MagicMock()
    service.record_event.return_value = uuid4()

    return service


@pytest.fixture
def adapter(audit_service):
    return GatewayAuditAdapter(audit_service=audit_service)


@pytest.fixture
def success_context():
    context = GatewayRequestContext(agent_id="customer_support")

    context.model = "ollama_chat/qwen3:1.7b"
    context.input_action = InputAction.ALLOW
    context.output_action = OutputAction.ALLOW
    context.injection_risk_score = 0
    context.prompt_tokens = 24
    context.completion_tokens = 52
    context.total_tokens = 76
    context.llm_latency_ms = 5000.0

    return context


# ==========================================
# Test 1: Successful gateway request
# ==========================================


def test_record_success(
    adapter,
    audit_service,
    success_context,
):
    event_id = adapter.record_success(success_context)

    assert event_id == audit_service.record_event.return_value

    audit_service.record_event.assert_called_once()

    event = audit_service.record_event.call_args.args[0]

    assert event.status == "SUCCESS"
    assert event.http_status == 200
    assert event.total_tokens == 76
    assert event.request_id == success_context.request_id


# ==========================================
# Test 2: Prompt injection rejection
# ==========================================


def test_record_prompt_rejection(
    adapter,
    audit_service,
):
    context = GatewayRequestContext(agent_id="customer_support")

    context.input_action = InputAction.BLOCK
    context.injection_risk_score = 80

    adapter.record_error(
        context,
        GatewayErrorCode.PROMPT_REJECTED,
    )

    event = audit_service.record_event.call_args.args[0]

    assert event.status == "REJECTED"
    assert event.http_status == 403
    assert event.input_action == "BLOCK"
    assert event.total_tokens is None


# ==========================================
# Test 3: Unauthorized agent
# ==========================================


def test_record_unauthorized_agent(
    adapter,
    audit_service,
):
    context = GatewayRequestContext(agent_id="demo@example.com")

    adapter.record_error(
        context,
        GatewayErrorCode.UNAUTHORIZED_AGENT,
    )

    event = audit_service.record_event.call_args.args[0]

    assert event.agent_id is None
    assert event.status == "REJECTED"
    assert event.http_status == 403


# ==========================================
# Test 4: LLM timeout
# ==========================================


def test_record_llm_timeout(
    adapter,
    audit_service,
):
    context = GatewayRequestContext(agent_id="customer_support")

    context.input_action = InputAction.MASK
    context.input_sensitive_entities = 3

    adapter.record_error(
        context,
        GatewayErrorCode.LLM_TIMEOUT,
    )

    event = audit_service.record_event.call_args.args[0]

    assert event.status == "FAILED"
    assert event.http_status == 504
    assert event.input_sensitive_entities == 3
    assert event.input_action == "MASK"


# ==========================================
# Test 5: Internal application error
# ==========================================


def test_record_internal_error(
    adapter,
    audit_service,
):
    context = GatewayRequestContext(agent_id="customer_support")

    adapter.record_error(
        context,
        GatewayErrorCode.INTERNAL_ERROR,
    )

    event = audit_service.record_event.call_args.args[0]

    assert event.status == "FAILED"
    assert event.http_status == 500


# ==========================================
# Test 6: Invalid audit metadata
# ==========================================


def test_invalid_success_metadata(
    adapter,
    audit_service,
):
    context = GatewayRequestContext(agent_id="customer_support")

    with pytest.raises(AuditValidationError):
        adapter.record_success(context)

    audit_service.record_event.assert_not_called()


# ==========================================
# Test 7: Audit persistence failure
# ==========================================


def test_audit_persistence_failure(
    adapter,
    audit_service,
    success_context,
):
    audit_service.record_event.side_effect = AuditPersistenceError(
        "Unable to persist audit event"
    )

    with pytest.raises(AuditPersistenceError):
        adapter.record_success(success_context)


# ==========================================
# Test 8: Sensitive metadata exclusion
# ==========================================


def test_audit_metadata_excludes_raw_content(
    adapter,
    audit_service,
    success_context,
):
    adapter.record_success(success_context)

    event = audit_service.record_event.call_args.args[0]

    payload = event.model_dump()

    assert "prompt" not in payload
    assert "response" not in payload
    assert "api_key" not in payload
    assert "password" not in payload
