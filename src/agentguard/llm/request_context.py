import time
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from agentguard.audit.enums import (
    InputAction,
    OutputAction,
)
from agentguard.core.agent_registry import (
    get_registered_agent,
)


@dataclass(slots=True)
class GatewayRequestContext:
    """Metadata collected during gateway processing."""

    agent_id: str | None

    request_id: UUID = field(
        default_factory=uuid4
    )

    start_time: float = field(
        default_factory=time.perf_counter,
        repr=False,
    )

    model: str | None = None

    input_action: InputAction | None = None
    output_action: OutputAction | None = None

    injection_risk_score: int | None = None

    input_sensitive_entities: int | None = None
    output_sensitive_entities: int | None = None

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None

    llm_latency_ms: float | None = None

    def __post_init__(self) -> None:
        """Remove unregistered agent identifiers."""

        self.agent_id = get_registered_agent(
            self.agent_id
        )

    @property
    def total_latency_ms(self) -> float:
        """Elapsed gateway processing time."""

        return round(
            (time.perf_counter() - self.start_time)
            * 1000,
            2,
        )