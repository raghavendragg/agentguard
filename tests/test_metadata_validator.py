import pytest

from agentguard.audit.enums import (
    InputAction,
    OutputAction,
)
from agentguard.core.metadata_validator import (
    MAX_POSTGRES_INTEGER,
    MetadataValidationError,
    validate_boolean,
    validate_count,
    validate_input_action,
    validate_latency,
    validate_output_action,
    validate_risk_score,
)


# ==========================================
# Count validation: 12 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        0,
        100,
        MAX_POSTGRES_INTEGER,
    ],
)
def test_valid_count(value):
    assert validate_count(value) == value


@pytest.mark.parametrize(
    "value",
    [
        -1,
        MAX_POSTGRES_INTEGER + 1,
        True,
        False,
        10.5,
        "100",
        [],
        None,
    ],
)
def test_invalid_count(value):
    with pytest.raises(MetadataValidationError):
        validate_count(value)


def test_optional_count():
    assert (
        validate_count(
            None,
            allow_none=True,
        )
        is None
    )


# ==========================================
# Risk score validation: 8 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        0,
        50,
        100,
    ],
)
def test_valid_risk_score(value):
    assert validate_risk_score(value) == value


@pytest.mark.parametrize(
    "value",
    [
        -1,
        101,
        True,
        "50",
        50.5,
    ],
)
def test_invalid_risk_score(value):
    with pytest.raises(MetadataValidationError):
        validate_risk_score(value)


# ==========================================
# Latency validation: 10 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        0,
        100,
        100.25,
    ],
)
def test_valid_latency(value):
    result = validate_latency(value)

    assert result == float(value)
    assert isinstance(result, float)


@pytest.mark.parametrize(
    "value",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        "100.5",
        10**400,
    ],
)
def test_invalid_latency(value):
    with pytest.raises(MetadataValidationError):
        validate_latency(value)


# ==========================================
# Input action validation: 6 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        "ALLOW",
        "MASK",
        "FLAG",
        "BLOCK",
    ],
)
def test_valid_input_action(value):
    assert validate_input_action(value) == InputAction(value)


@pytest.mark.parametrize(
    "value",
    [
        "UNKNOWN",
        None,
    ],
)
def test_invalid_input_action(value):
    with pytest.raises(MetadataValidationError):
        validate_input_action(value)


# ==========================================
# Output action validation: 4 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        "ALLOW",
        "MASK",
    ],
)
def test_valid_output_action(value):
    assert validate_output_action(value) == OutputAction(value)


@pytest.mark.parametrize(
    "value",
    [
        "BLOCK",
        "UNKNOWN",
    ],
)
def test_invalid_output_action(value):
    with pytest.raises(MetadataValidationError):
        validate_output_action(value)


# ==========================================
# Boolean validation: 5 tests
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
    ],
)
def test_valid_boolean(value):
    assert validate_boolean(value) is value


@pytest.mark.parametrize(
    "value",
    [
        1,
        "true",
        None,
    ],
)
def test_invalid_boolean(value):
    with pytest.raises(MetadataValidationError):
        validate_boolean(value)
