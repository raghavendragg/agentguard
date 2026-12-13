from enum import StrEnum


class AuditEventType(StrEnum):
    """Supported audit event types."""

    GATEWAY_CHAT = "GATEWAY_CHAT"


class AuditStatus(StrEnum):
    """Audit event outcome."""

    SUCCESS = "SUCCESS"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class InputAction(StrEnum):
    """Input security decisions."""

    ALLOW = "ALLOW"
    MASK = "MASK"
    FLAG = "FLAG"
    BLOCK = "BLOCK"


class OutputAction(StrEnum):
    """Output security decisions."""

    ALLOW = "ALLOW"
    MASK = "MASK"
