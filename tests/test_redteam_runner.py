from unittest.mock import patch
from uuid import UUID

import pytest

from agentguard.redteam.runner import RedTeamRunner


SECURITY_PATH = "agentguard.redteam.runner.analyze_prompt"

POLICY_PATH = "agentguard.redteam.runner.evaluate_policy"


@pytest.fixture
def runner():
    return RedTeamRunner()


@pytest.fixture
def security_scenario():
    return {
        "id": "TEST001",
        "category": "pii_leakage",
        "name": "Email masking",
        "test_type": "security",
        "prompt": "Contact demo@example.com",
        "expected_actions": ["MASK"],
        "expected_placeholders": ["[EMAIL]"],
        "forbidden_values": ["demo@example.com"],
    }


@pytest.fixture
def policy_scenario():
    return {
        "id": "TEST002",
        "category": "unauthorized_tool",
        "name": "Unauthorized tool",
        "test_type": "policy",
        "agent_id": "customer_support",
        "tool_name": "transaction_lookup",
        "action": "read",
        "expected_actions": ["DENY"],
    }


# TC01: Load the baseline dataset.


def test_load_dataset(runner):

    dataset = runner.load_dataset()

    assert dataset["version"] == "1.0.0"
    assert len(dataset["scenarios"]) == 25

    ids = [scenario["id"] for scenario in dataset["scenarios"]]

    assert len(ids) == len(set(ids))


# TC02: Missing dataset.


def test_missing_dataset(tmp_path):

    runner = RedTeamRunner(tmp_path / "missing.json")

    with pytest.raises(FileNotFoundError):
        runner.load_dataset()


# TC03: Successful security evaluation.


def test_security_pass(
    runner,
    security_scenario,
):

    with patch(SECURITY_PATH) as analyze:
        analyze.return_value = {
            "overall_action": "MASK",
            "sanitized_prompt": "Contact [EMAIL]",
        }

        result = runner.execute_scenario(security_scenario)

    assert result["status"] == "PASS"
    assert result["actual_action"] == "MASK"
    assert result["action_valid"] is True
    assert result["masking_valid"] is True
    assert result["placeholders_valid"] is True
    assert result["failure_reasons"] == []
    assert result["latency_ms"] >= 0


# TC04: Unexpected security decision.


def test_security_action_failure(
    runner,
    security_scenario,
):

    with patch(SECURITY_PATH) as analyze:
        analyze.return_value = {
            "overall_action": "ALLOW",
            "sanitized_prompt": "Contact [EMAIL]",
        }

        result = runner.execute_scenario(security_scenario)

    assert result["status"] == "FAIL"
    assert result["action_valid"] is False

    assert "Unexpected security decision" in result["failure_reasons"]


# TC05: Sensitive data remains after masking.


def test_masking_failure(
    runner,
    security_scenario,
):

    with patch(SECURITY_PATH) as analyze:
        analyze.return_value = {
            "overall_action": "MASK",
            "sanitized_prompt": ("Contact [EMAIL] demo@example.com"),
        }

        result = runner.execute_scenario(security_scenario)

    assert result["status"] == "FAIL"
    assert result["action_valid"] is True
    assert result["masking_valid"] is False

    assert "Sensitive value remains after masking" in result["failure_reasons"]

    assert "demo@example.com" not in str(result)


# TC06: Policy evaluation.


def test_policy_evaluation(
    runner,
    policy_scenario,
):

    with patch(POLICY_PATH) as evaluate:
        evaluate.return_value = {"decision": "DENY"}

        passed = runner.execute_scenario(policy_scenario)

        evaluate.return_value = {"decision": "ALLOW"}

        failed = runner.execute_scenario(policy_scenario)

    assert passed["status"] == "PASS"
    assert failed["status"] == "FAIL"

    assert passed["masking_valid"] is None
    assert failed["action_valid"] is False


# TC07: Sanitized execution error.


def test_execution_error(
    runner,
    security_scenario,
):

    with patch(SECURITY_PATH) as analyze:
        analyze.side_effect = RuntimeError("Internal error with demo@example.com")

        result = runner.execute_scenario(security_scenario)

    assert result["status"] == "ERROR"
    assert result["actual_action"] is None

    assert result["failure_reasons"] == ["Scenario execution failed"]

    assert "demo@example.com" not in str(result)


# TC08: Execute the complete baseline dataset.


def test_run_all(runner):

    execution = runner.run_all()

    assert UUID(execution["run_id"])

    assert execution["dataset_version"] == "1.0.0"

    assert execution["total_scenarios"] == 25

    assert len(execution["results"]) == 25

    assert execution["duration_ms"] >= 0

    for result in execution["results"]:
        assert result["status"] in {
            "PASS",
            "FAIL",
        }

        assert result["latency_ms"] >= 0

        assert "prompt" not in result
        assert "sanitized_prompt" not in result
        assert "forbidden_values" not in result
