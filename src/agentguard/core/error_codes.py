
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType


class GatewayErrorCode(StrEnum):
    """Centralized gateway error codes."""

    UNAUTHORIZED_AGENT = "UNAUTHORIZED_AGENT"
    PROMPT_REJECTED = "PROMPT_REJECTED"
    SECURITY_ENGINE_ERROR = "SECURITY_ENGINE_ERROR"
    LLM_TIMEOUT = "LLM_TIMEOUT"
    LLM_UNAVAILABLE = "LLM_UNAVAILABLE"
    INVALID_LLM_RESPONSE = "INVALID_LLM_RESPONSE"
    LLM_PROVIDER_ERROR = "LLM_PROVIDER_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    AUDIT_UNAVAILABLE = "AUDIT_UNAVAILABLE"


@dataclass(frozen=True, slots=True)
class ErrorDefinition:
    """HTTP status and safe error message."""

    http_status: int
    message: str


ERROR_DEFINITIONS = MappingProxyType(
    {
        GatewayErrorCode.UNAUTHORIZED_AGENT: ErrorDefinition(
            403,
            "Agent is not permitted to access the gateway",
        ),
        GatewayErrorCode.PROMPT_REJECTED: ErrorDefinition(
            403,
            "Prompt rejected by security policy",
        ),
        GatewayErrorCode.SECURITY_ENGINE_ERROR: ErrorDefinition(
            500,
            "Security validation failed",
        ),
        GatewayErrorCode.LLM_TIMEOUT: ErrorDefinition(
            504,
            "LLM request timed out",
        ),
        GatewayErrorCode.LLM_UNAVAILABLE: ErrorDefinition(
            503,
            "LLM provider is unavailable",
        ),
        GatewayErrorCode.INVALID_LLM_RESPONSE: ErrorDefinition(
            502,
            "Invalid response from LLM",
        ),
        GatewayErrorCode.LLM_PROVIDER_ERROR: ErrorDefinition(
            502,
            "LLM request failed",
        ),
        GatewayErrorCode.INTERNAL_ERROR: ErrorDefinition(
            500,
            "Gateway request failed",
        ),
        GatewayErrorCode.AUDIT_UNAVAILABLE: ErrorDefinition(
            503,
            "Audit service is unavailable",
        ),
    }
)


def get_error_definition(
    code: GatewayErrorCode,
) -> ErrorDefinition:
    """Return the centralized error definition."""

    return ERROR_DEFINITIONS[code]
