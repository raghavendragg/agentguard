from uuid import UUID

from agentguard.audit.enums import InputAction
from agentguard.llm.request_context import (
    GatewayRequestContext,
)


def test_context_request_id():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert isinstance(context.request_id, UUID)


def test_unique_request_ids():
    first = GatewayRequestContext(
        agent_id="customer_support"
    )

    second = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert first.request_id != second.request_id


def test_registered_agent_preserved():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert context.agent_id == "customer_support"


def test_unknown_agent_removed():
    context = GatewayRequestContext(
        agent_id="unknown_agent"
    )

    assert context.agent_id is None


def test_sensitive_agent_removed():
    context = GatewayRequestContext(
        agent_id="demo@example.com"
    )

    assert context.agent_id is None
    assert "demo@example.com" not in repr(context)


def test_default_metadata():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert context.input_action is None
    assert context.output_action is None
    assert context.model is None
    assert context.total_tokens is None


def test_security_metadata_preserved():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    context.input_action = InputAction.MASK
    context.input_sensitive_entities = 3
    context.injection_risk_score = 0

    assert context.input_action == "MASK"
    assert context.input_sensitive_entities == 3
    assert context.injection_risk_score == 0


def test_latency_measurement():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert context.total_latency_ms >= 0


def test_no_raw_content_fields():
    context = GatewayRequestContext(
        agent_id="customer_support"
    )

    assert not hasattr(context, "prompt")
    assert not hasattr(context, "response")
    assert not hasattr(context, "api_key")