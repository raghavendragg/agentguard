import pytest

from agentguard.core.agent_registry import (
    AgentID,
    REGISTERED_AGENTS,
    get_registered_agent,
    is_registered_agent,
)


def test_registered_agent_count():
    assert len(REGISTERED_AGENTS) == 3


@pytest.mark.parametrize(
    "agent_id",
    [
        "customer_support",
        "financial_analyst",
        "hr_assistant",
    ],
)
def test_registered_agent(agent_id):
    assert is_registered_agent(agent_id) is True


@pytest.mark.parametrize(
    "agent_id",
    [
        "unknown_agent",
        "",
        "CUSTOMER_SUPPORT",
        "demo@example.com",
        None,
    ],
)
def test_unregistered_agent(agent_id):
    assert is_registered_agent(agent_id) is False


def test_get_registered_agent():
    assert (
        get_registered_agent("customer_support")
        == "customer_support"
    )


def test_unknown_agent_not_returned():
    assert get_registered_agent("unknown_agent") is None


def test_sensitive_agent_not_returned():
    assert get_registered_agent("demo@example.com") is None


def test_agent_enum_consistency():
    assert REGISTERED_AGENTS == {
        agent.value for agent in AgentID
    }