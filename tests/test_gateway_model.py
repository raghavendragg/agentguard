from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from agentguard.main import app

client = TestClient(app)

GATEWAY_URL = "/api/v1/gateway/chat"

PROVIDER_PATH = "agentguard.llm.gateway_service.LLMProvider"

AUDIT_PATH = "agentguard.llm.gateway_audit.AuditService"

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


# TC01: Configured model matches reported model.


def test_matching_model(dependencies):
    provider, audit_service = dependencies

    response = send_request()

    assert response.status_code == 200
    assert response.json()["model"] == MODEL_NAME

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"
    assert event.model == MODEL_NAME

    provider.generate.assert_called_once()


# TC02: Approved model alias is normalized.


def test_approved_model_alias(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["model"] = "qwen3:1.7b"

    response = send_request()

    assert response.status_code == 200
    assert response.json()["model"] == MODEL_NAME

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"
    assert event.model == MODEL_NAME


# TC03: Unexpected model is rejected.


def test_untrusted_model(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["model"] = "llama3:8b"

    response = send_request()

    assert response.status_code == 502

    assert response.json()["detail"]["code"] == "INVALID_LLM_RESPONSE"

    event = get_audit_event(audit_service)

    assert event.status == "FAILED"
    assert event.model == MODEL_NAME
    assert event.total_tokens is None

    assert "llama3:8b" not in response.text


# TC04: Invalid configured model prevents invocation.


def test_invalid_configured_model(dependencies):
    provider, audit_service = dependencies

    provider.config.model = "invalid model name"

    response = send_request()

    assert response.status_code == 500

    assert response.json()["detail"]["code"] == "INTERNAL_ERROR"

    provider.generate.assert_not_called()

    event = get_audit_event(audit_service)

    assert event.status == "FAILED"
    assert event.model is None

    assert "invalid model name" not in response.text


# TC05: Unsupported finish reason is rejected.


def test_invalid_finish_reason(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["finish_reason"] = "demo@example.com"

    response = send_request()

    assert response.status_code == 502

    assert response.json()["detail"]["code"] == "INVALID_LLM_RESPONSE"

    event = get_audit_event(audit_service)

    assert event.status == "FAILED"
    assert event.total_tokens is None

    assert "demo@example.com" not in response.text
    assert "demo@example.com" not in event.model_dump_json()


# TC06: Valid length-based termination is accepted.


def test_length_finish_reason(dependencies):
    provider, audit_service = dependencies

    provider.generate.return_value["finish_reason"] = "length"

    response = send_request()

    assert response.status_code == 200
    assert response.json()["finish_reason"] == "length"

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"


def test_groq_model_alias_normalized(
    dependencies,
):
    provider, audit_service = dependencies

    configured_model = "groq/openai/gpt-oss-20b"

    provider.config.model = configured_model

    provider.generate.return_value["model"] = "openai/gpt-oss-20b"

    response = send_request()

    assert response.status_code == 200

    assert response.json()["model"] == configured_model

    event = get_audit_event(audit_service)

    assert event.status == "SUCCESS"
    assert event.model == configured_model
    assert event.total_tokens == 30

    provider.generate.assert_called_once()


def test_untrusted_groq_gateway_model(
    dependencies,
):
    provider, audit_service = dependencies

    configured_model = "groq/openai/gpt-oss-20b"

    provider.config.model = configured_model

    provider.generate.return_value["model"] = "openai/gpt-oss-120b"

    response = send_request()

    assert response.status_code == 502

    assert response.json()["detail"]["code"] == "INVALID_LLM_RESPONSE"

    event = get_audit_event(audit_service)

    assert event.status == "FAILED"
    assert event.model == configured_model
    assert event.total_tokens is None

    assert "openai/gpt-oss-120b" not in response.text
