from enum import StrEnum


class AgentID(StrEnum):
    """Registered AgentGaurd agent identifiers."""

    CUSTOMER_SUPPORT = "customer_support"
    FINANCIAL_ANALYST = "financial_analyst"
    HR_ASSISTANT = "hr_assistant"


REGISTERED_AGENTS = frozenset(
    agent.value for agent in AgentID
)


def is_registered_agent(agent_id: str) -> bool:
    """Check whether an agent is registered."""

    return (
        isinstance(agent_id, str)
        and agent_id in REGISTERED_AGENTS
    )


def get_registered_agent(
    agent_id: str,
) -> str | None:
    """Return a trusted agent identifier or None."""

    if is_registered_agent(agent_id):
        return AgentID(agent_id).value

    return None