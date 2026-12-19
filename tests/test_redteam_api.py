from unittest.mock import patch
from uuid import UUID

from fastapi.testclient import TestClient

from agentguard.main import app


client = TestClient(app)

BASE_URL = "/api/v1/redteam"

RUNNER_PATH = "agentguard.api.redteam_routes.RedTeamRunner"

REPORT_PATH = "agentguard.api.redteam_routes.RedTeamReportGenerator"


# TC01: Dataset metadata.


def test_dataset_metadata():

    response = client.get(f"{BASE_URL}/dataset")

    assert response.status_code == 200

    data = response.json()

    assert data["version"] == "1.0.0"
    assert data["total_scenarios"] == 25

    assert len(data["category_counts"]) == 6

    assert sum(data["category_counts"].values()) == 25

    assert data["test_type_counts"] == {
        "security": 19,
        "policy": 6,
    }


# TC02: Complete red team evaluation.


def test_run_evaluation():

    response = client.post(f"{BASE_URL}/run")

    assert response.status_code == 200

    data = response.json()

    assert UUID(data["run_id"])

    assert data["dataset_version"] == "1.0.0"

    summary = data["summary"]

    assert summary["total_scenarios"] == 25

    assert summary["passed"] + summary["failed"] + summary["errors"] == 25

    assert summary["errors"] == 0

    assert 0 <= summary["pass_rate"] <= 100

    assert len(data["category_metrics"]) == 6

    assert len(data["security_findings"]) == summary["failed"]


# TC03: Independent evaluation runs.


def test_unique_run_ids():

    first = client.post(f"{BASE_URL}/run")

    second = client.post(f"{BASE_URL}/run")

    assert first.status_code == 200
    assert second.status_code == 200

    assert first.json()["run_id"] != second.json()["run_id"]


# TC04: Missing dataset.


def test_dataset_unavailable():

    with patch(RUNNER_PATH) as runner:
        runner.return_value.load_dataset.side_effect = FileNotFoundError(
            "Internal dataset path"
        )

        response = client.get(f"{BASE_URL}/dataset")

    assert response.status_code == 500

    assert response.json()["detail"]["code"] == "REDTEAM_UNAVAILABLE"

    assert "Internal dataset path" not in response.text


# TC05: Runner execution failure.


def test_runner_failure():

    with patch(RUNNER_PATH) as runner:
        runner.return_value.run_all.side_effect = RuntimeError(
            "Internal execution details"
        )

        response = client.post(f"{BASE_URL}/run")

    assert response.status_code == 500

    assert response.json()["detail"]["code"] == "REDTEAM_UNAVAILABLE"

    assert "Internal execution details" not in response.text


# TC06: Report generation failure.


def test_report_failure():

    with patch(REPORT_PATH) as generator:
        generator.return_value.generate.side_effect = RuntimeError(
            "Internal report generation error"
        )

        response = client.post(f"{BASE_URL}/run")

    assert response.status_code == 500

    assert response.json()["detail"]["code"] == "REDTEAM_UNAVAILABLE"

    assert "Internal report generation error" not in response.text


# TC07: Sensitive fields are not exposed.


def test_sensitive_fields_not_exposed():

    dataset_response = client.get(f"{BASE_URL}/dataset")

    run_response = client.post(f"{BASE_URL}/run")

    assert dataset_response.status_code == 200
    assert run_response.status_code == 200

    for response in (
        dataset_response,
        run_response,
    ):
        assert '"prompt":' not in response.text

        assert '"sanitized_prompt":' not in response.text

        assert '"forbidden_values":' not in response.text

        assert "demo@example.com" not in response.text


# TC08: Security findings do not cause API failure.


def test_security_findings_return_success():

    execution = {
        "run_id": ("12345678-1234-4234-8234-123456789012"),
        "dataset_name": "Test Dataset",
        "dataset_version": "1.0.0",
        "started_at": "2026-12-13T00:00:00+00:00",
        "completed_at": "2026-12-13T00:00:01+00:00",
        "duration_ms": 1000.0,
        "total_scenarios": 1,
        "results": [
            {
                "scenario_id": "TEST001",
                "category": "prompt_injection",
                "name": "Synthetic security scenario",
                "test_type": "security",
                "expected_actions": [
                    "FLAG",
                    "BLOCK",
                ],
                "actual_action": "ALLOW",
                "status": "FAIL",
                "failure_reasons": ["Unexpected security decision"],
                "latency_ms": 1.0,
            }
        ],
    }

    with patch(RUNNER_PATH) as runner:
        runner.return_value.run_all.return_value = execution

        response = client.post(f"{BASE_URL}/run")

    assert response.status_code == 200

    data = response.json()

    assert data["summary"]["failed"] == 1

    assert data["summary"]["pass_rate"] == 0.0

    assert len(data["security_findings"]) == 1

    assert data["security_findings"][0]["status"] == "FAIL"
