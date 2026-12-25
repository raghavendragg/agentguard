import re
from types import MappingProxyType

from agentguard.core.metadata_validator import (
    MetadataValidationError,
)

MAX_MODEL_IDENTIFIER_LENGTH = 200

MODEL_IDENTIFIER_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}")


# Explicit aliases for currently supported models.
TRUSTED_MODEL_ALIASES = MappingProxyType(
    {
        "ollama_chat/qwen3:1.7b": frozenset(
            {
                "qwen3:1.7b",
            }
        ),
        "groq/openai/gpt-oss-20b": frozenset(
            {
                "openai/gpt-oss-20b",
            }
        ),
    }
)


ALLOWED_FINISH_REASONS = frozenset(
    {
        "stop",
        "length",
    }
)


def validate_model_identifier(value: object) -> str:
    """Validate the format of a model identifier."""

    if not isinstance(value, str):
        raise MetadataValidationError("Invalid model identifier type")

    if not 1 <= len(value) <= MAX_MODEL_IDENTIFIER_LENGTH:
        raise MetadataValidationError("Invalid model identifier length")

    if MODEL_IDENTIFIER_PATTERN.fullmatch(value) is None:
        raise MetadataValidationError("Invalid model identifier format")

    return value


def validate_reported_model(
    configured_model: object,
    reported_model: object,
) -> str:
    """Validate reported model against trusted configuration."""

    trusted_model = validate_model_identifier(configured_model)

    actual_model = validate_model_identifier(reported_model)

    if actual_model == trusted_model:
        return trusted_model

    permitted_aliases = TRUSTED_MODEL_ALIASES.get(
        trusted_model,
        frozenset(),
    )

    if actual_model in permitted_aliases:
        return trusted_model

    raise MetadataValidationError("Unrecognized provider model identifier")


def validate_finish_reason(
    value: object,
) -> str | None:
    """Validate supported completion termination reasons."""

    if value is None:
        return None

    if not isinstance(value, str):
        raise MetadataValidationError("Invalid finish reason type")

    if value not in ALLOWED_FINISH_REASONS:
        raise MetadataValidationError("Unsupported finish reason")

    return value
