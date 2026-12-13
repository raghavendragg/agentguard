import pytest

from agentguard.core.error_codes import (
    ERROR_DEFINITIONS,
    GatewayErrorCode,
    get_error_definition,
)


def test_all_error_codes_defined():
    assert set(ERROR_DEFINITIONS) == set(
        GatewayErrorCode
    )


@pytest.mark.parametrize(
    "code, expected_status",
    [
        ("UNAUTHORIZED_AGENT", 403),
        ("PROMPT_REJECTED", 403),
        ("SECURITY_ENGINE_ERROR", 500),
        ("LLM_TIMEOUT", 504),
        ("LLM_UNAVAILABLE", 503),
        ("INVALID_LLM_RESPONSE", 502),
        ("LLM_PROVIDER_ERROR", 502),
        ("INTERNAL_ERROR", 500),
        ("AUDIT_UNAVAILABLE", 503),
    ],
)
def test_error_http_status(code, expected_status):
    definition = get_error_definition(
        GatewayErrorCode(code)
    )

    assert definition.http_status == expected_status


def test_error_messages_defined():
    for definition in ERROR_DEFINITIONS.values():
        assert definition.message.strip()


def test_error_definitions_immutable():
    with pytest.raises(TypeError):
        ERROR_DEFINITIONS["NEW_ERROR"] = None