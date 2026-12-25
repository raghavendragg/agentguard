import pytest

from agentguard.core.metadata_validator import (
    MetadataValidationError,
)
from agentguard.core.model_validator import (
    validate_finish_reason,
    validate_model_identifier,
    validate_reported_model,
)

CONFIGURED_MODEL = "ollama_chat/qwen3:1.7b"


# ==========================================
# TC01-TC05: Valid model identifiers
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        "ollama_chat/qwen3:1.7b",
        "qwen3:1.7b",
        "openai/gpt-4o-mini",
        "model_v1.0",
        "a" * 200,
    ],
)
def test_valid_model_identifier(value):
    assert validate_model_identifier(value) == value


# ==========================================
# TC06-TC15: Invalid model identifiers
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        None,
        True,
        123,
        "",
        " ",
        "a" * 201,
        "model name",
        "model\nname",
        "demo@example.com",
        "<script>",
    ],
)
def test_invalid_model_identifier(value):
    with pytest.raises(MetadataValidationError):
        validate_model_identifier(value)


# ==========================================
# TC16-TC17: Trusted model matches
# ==========================================


@pytest.mark.parametrize(
    "reported_model",
    [
        "ollama_chat/qwen3:1.7b",
        "qwen3:1.7b",
    ],
)
def test_trusted_model_match(reported_model):
    result = validate_reported_model(
        CONFIGURED_MODEL,
        reported_model,
    )

    assert result == CONFIGURED_MODEL


# ==========================================
# TC18-TC24: Untrusted model identifiers
# ==========================================


@pytest.mark.parametrize(
    "reported_model",
    [
        "qwen3:8b",
        "llama3:8b",
        "unauthorized-model",
        "ollama_chat/qwen3:1.7b-extra",
        "QWEN3:1.7B",
        None,
        "",
    ],
)
def test_untrusted_reported_model(reported_model):
    with pytest.raises(MetadataValidationError):
        validate_reported_model(
            CONFIGURED_MODEL,
            reported_model,
        )


# ==========================================
# TC25: Invalid configured model
# ==========================================


def test_invalid_configured_model():
    with pytest.raises(MetadataValidationError):
        validate_reported_model(
            None,
            "qwen3:1.7b",
        )


# ==========================================
# TC26: No implicit aliases
# ==========================================


def test_unregistered_alias_rejected():
    with pytest.raises(MetadataValidationError):
        validate_reported_model(
            "ollama_chat/llama3:8b",
            "llama3:8b",
        )


# ==========================================
# TC27-TC29: Valid finish reasons
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        "stop",
        "length",
        None,
    ],
)
def test_valid_finish_reason(value):
    assert validate_finish_reason(value) == value


# ==========================================
# TC30-TC35: Invalid finish reasons
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        "",
        "unknown",
        "tool_calls",
        "demo@example.com",
        True,
        123,
    ],
)
def test_invalid_finish_reason(value):
    with pytest.raises(MetadataValidationError):
        validate_finish_reason(value)


@pytest.mark.parametrize(
    "reported_model",
    [
        "groq/openai/gpt-oss-20b",
        "openai/gpt-oss-20b",
    ],
)
def test_trusted_groq_model_match(
    reported_model,
):
    configured_model = "groq/openai/gpt-oss-20b"

    result = validate_reported_model(
        configured_model=configured_model,
        reported_model=reported_model,
    )

    assert result == configured_model


@pytest.mark.parametrize(
    "reported_model",
    [
        "openai/gpt-oss-120b",
        "qwen3:1.7b",
    ],
)
def test_untrusted_groq_model_rejected(
    reported_model,
):
    with pytest.raises(MetadataValidationError):
        validate_reported_model(
            configured_model="groq/openai/gpt-oss-20b",
            reported_model=reported_model,
        )
