import math

from agentguard.audit.enums import InputAction, OutputAction


MAX_POSTGRES_INTEGER = 2_147_483_647


class MetadataValidationError(ValueError):
    """Raised when execution metadata is invalid."""


def validate_count(
    value: object,
    *,
    allow_none: bool = False,
) -> int | None:
    """Validate a non-negative PostgreSQL integer."""

    if value is None and allow_none:
        return None

    # Explicitly reject bool, float and string values.
    if type(value) is not int:
        raise MetadataValidationError("Invalid count type")

    if not 0 <= value <= MAX_POSTGRES_INTEGER:
        raise MetadataValidationError("Count outside permitted range")

    return value


def validate_risk_score(value: object) -> int:
    """Validate an injection risk score."""

    if type(value) is not int:
        raise MetadataValidationError("Invalid risk score type")

    if not 0 <= value <= 100:
        raise MetadataValidationError("Risk score outside permitted range")

    return value


def validate_latency(value: object) -> float:
    """Validate a finite, non-negative latency."""

    if type(value) not in (int, float):
        raise MetadataValidationError("Invalid latency type")

    try:
        latency = float(value)

    except (OverflowError, ValueError):
        raise MetadataValidationError("Invalid latency value") from None

    if not math.isfinite(latency):
        raise MetadataValidationError("Latency must be finite")

    if latency < 0:
        raise MetadataValidationError("Latency cannot be negative")

    return latency


def validate_input_action(
    value: object,
) -> InputAction:
    """Validate an input security decision."""

    if not isinstance(value, str):
        raise MetadataValidationError("Invalid input security action")

    try:
        return InputAction(value)

    except ValueError:
        raise MetadataValidationError("Invalid input security action") from None


def validate_output_action(
    value: object,
) -> OutputAction:
    """Validate an output security decision."""

    if not isinstance(value, str):
        raise MetadataValidationError("Invalid output security action")

    try:
        return OutputAction(value)

    except ValueError:
        raise MetadataValidationError("Invalid output security action") from None


def validate_boolean(value: object) -> bool:
    """Validate an actual boolean value."""

    if type(value) is not bool:
        raise MetadataValidationError("Invalid boolean metadata")

    return value
