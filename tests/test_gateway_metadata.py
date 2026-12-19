
from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from agentguard.core.metadata_validator import (
    MAX_POSTGRES_INTEGER,
)
from agentguard.main import app


client = TestClient(app)

GATEWAY_URL = "/api/v1/gateway/chat"

PROVIDER_PATH = (
    "agentguard.llm.gateway_service.LLMProvider"
)

AUDIT_PATH = (
    "agentguard.llm.gateway_audit.AuditService"
)

SECURITY_PATH = (
    "agentguard.llm.gateway_service.analyze_prompt"
)

OUTPUT_SECURITY_PATH = (
    "agentguard.llm.gateway_service.detect_sensitive_data"
)

MODEL_NAME = "ollama_chat/qwen3:1.7b"


@pytest.fixture
def dependencies():
    with (
        patch(PROVIDER_PATH) as provider_class,
        patch(AUDIT_PATH) as audit_class,
    ):
        provider = provider_class.return_value

        provider.config.model = MODEL_NAME

        provider.generate.return_value = {
            "model": MODEL_NAME,
            "response": "Artificial intelligence is a technology.",
            "finish_reason": "stop",
            "usage": {
                "prompt_tokens": 20,
                "completion_tokens": 10,
                "total_tokens": 30,
            },
            "latency_ms": 100.0,
        }

        audit_service = audit_class.return_value

        audit_service.record_event.return_value = uuid4()

        yield provider, audit_service


def send_request():
    return client.post(
        GATEWAY_URL,
        json={
            "agent_id": "customer_support",
            "prompt": "What is artificial intelligence?",
        },
    )


def get_audit_event(audit_service):
    audit_service.record_event.assert_called_once()

    return audit_service.record_event.call_args.args[0]


def assert_failed_event(
    response,
    audit_service,
    http_status,
    error_code,
):
    assert response.status_code == http_status

    detail = response.json()["detail"]

    assert detail["code"] == error_code

    event = get_audit_event(audit_service)

    assert event.status == "FAILED"
    assert event.http_status == http_status
    assert event.error_code == error_code

    assert event.request_id == UUID(
        detail["request_id"]
    )

    assert (
        response.headers["X-Request-ID"]
        == detail["request_id"]
    )

    return event


# ==========================================
# TC01-TC07: Invalid token usage
# ==========================================


@pytest.mark.parametrize(
    "field,value",
    [
        ("prompt_tokens", -1),
        ("prompt_tokens", True),
        ("completion_tokens", -10),
        ("completion_tokens", "10"),
        ("total_tokens", 30.5),
        ("total_tokens", MAX_POSTGRES_INTEGER + 1),
        ("total_tokens", False),
    ],
)
def test_invalid_token_usage(
    dependencies,
    field,
    value,
):
    provider, audit_service = dependencies

    provider.generate.return_value["usage"][field] = value

    response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        502,
        "INVALID_LLM_RESPONSE",
    )

    # No partial usage metadata may enter the audit context.
    assert event.prompt_tokens is None
    assert event.completion_tokens is None
    assert event.total_tokens is None
    assert event.llm_latency_ms is None

    assert event.input_action == "ALLOW"
    assert event.output_action is None

    provider.generate.assert_called_once()


# ==========================================
# TC08-TC12: Invalid latency
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        -1,
        float("nan"),
        float("inf"),
        True,
        "100.0",
    ],
)
def test_invalid_llm_latency(
    dependencies,
    value,
):
    provider, audit_service = dependencies

    provider.generate.return_value["latency_ms"] = value

    response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        502,
        "INVALID_LLM_RESPONSE",
    )

    assert event.llm_latency_ms is None
    assert event.prompt_tokens is None
    assert event.completion_tokens is None
    assert event.total_tokens is None


# ==========================================
# TC13-TC16: Invalid provider response
# ==========================================


@pytest.mark.parametrize(
    "field,value",
    [
        ("usage", None),
        ("usage", []),
        ("response", ""),
        ("response", {"email": "demo@example.com"}),
    ],
)
def test_malformed_provider_response(
    dependencies,
    field,
    value,
):
    provider, audit_service = dependencies

    provider.generate.return_value[field] = value

    response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        502,
        "INVALID_LLM_RESPONSE",
    )

    assert event.total_tokens is None
    assert event.output_action is None

    assert "demo@example.com" not in response.text
    assert "demo@example.com" not in event.model_dump_json()


# ==========================================
# TC17-TC21: Invalid input security metadata
# ==========================================


@pytest.mark.parametrize(
    "action,risk_score,entity_count",
    [
        ("ALLOW", -1, 0),
        ("ALLOW", 101, 0),
        ("ALLOW", True, 0),
        ("MASK", 0, -1),
        ("UNKNOWN", 0, 0),
    ],
)
def test_invalid_input_security_metadata(
    dependencies,
    action,
    risk_score,
    entity_count,
):
    provider, audit_service = dependencies

    security_result = {
        "overall_action": action,
        "injection_analysis": {
            "risk_score": risk_score,
        },
        "pii_analysis": {
            "total_entities": entity_count,
        },
        "sanitized_prompt": "What is AI?",
    }

    with patch(
        SECURITY_PATH,
        return_value=security_result,
    ):
        response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        500,
        "SECURITY_ENGINE_ERROR",
    )

    assert event.input_action is None
    assert event.injection_risk_score is None
    assert event.input_sensitive_entities is None
    assert event.model is None

    provider.generate.assert_not_called()


# ==========================================
# TC22-TC23: Inconsistent input decisions
# ==========================================


@pytest.mark.parametrize(
    "action,risk_score,entity_count",
    [
        ("ALLOW", 90, 0),
        ("ALLOW", 0, 2),
    ],
)
def test_inconsistent_input_decision(
    dependencies,
    action,
    risk_score,
    entity_count,
):
    provider, audit_service = dependencies

    with patch(
        SECURITY_PATH,
        return_value={
            "overall_action": action,
            "injection_analysis": {
                "risk_score": risk_score,
            },
            "pii_analysis": {
                "total_entities": entity_count,
            },
            "sanitized_prompt": "What is AI?",
        },
    ):
        response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        500,
        "SECURITY_ENGINE_ERROR",
    )

    assert event.input_action is None
    assert event.injection_risk_score is None

    provider.generate.assert_not_called()


# ==========================================
# TC24-TC28: Invalid output security metadata
# ==========================================


@pytest.mark.parametrize(
    "contains_sensitive_data,entity_count",
    [
        ("true", 1),
        (True, -1),
        (False, 1),
        (True, 0),
        (True, MAX_POSTGRES_INTEGER + 1),
    ],
)
def test_invalid_output_security_metadata(
    dependencies,
    contains_sensitive_data,
    entity_count,
):
    provider, audit_service = dependencies

    raw_output = "Customer email: demo@example.com"

    provider.generate.return_value["response"] = raw_output

    with patch(
        OUTPUT_SECURITY_PATH,
        return_value={
            "contains_sensitive_data": contains_sensitive_data,
            "total_entities": entity_count,
            "masked_text": raw_output,
        },
    ):
        response = send_request()

    event = assert_failed_event(
        response,
        audit_service,
        500,
        "SECURITY_ENGINE_ERROR",
    )

    assert event.output_action is None
    assert event.output_sensitive_entities is None

    # Previously validated LLM metadata is preserved.
    assert event.total_tokens == 30
    assert event.llm_latency_ms == 100.0

    assert raw_output not in response.text
    assert raw_output not in event.model_dump_json()


# ==========================================
# TC29: Missing optional token usage
# ==========================================


def test_missing_optional_token_usage(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["usage"] = {
        "prompt_tokens": None,
        "completion_tokens": None,
        "total_tokens": None,
    }

    response = send_request()

    assert response.status_code == 200

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"
    assert event.prompt_tokens is None
    assert event.completion_tokens is None
    assert event.total_tokens is None


# ==========================================
# TC30: Maximum permitted token count
# ==========================================


def test_maximum_token_count(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["usage"] = {
        "prompt_tokens": MAX_POSTGRES_INTEGER,
        "completion_tokens": 0,
        "total_tokens": MAX_POSTGRES_INTEGER,
    }

    response = send_request()

    assert response.status_code == 200

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"

    assert event.prompt_tokens == MAX_POSTGRES_INTEGER
    assert event.total_tokens == MAX_POSTGRES_INTEGER
