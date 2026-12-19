import pytest

from agentguard.redteam.report import RedTeamReportGenerator
from agentguard.redteam.runner import RedTeamRunner


@pytest.fixture
def generator():
    return RedTeamReportGenerator()


def create_result(
    scenario_id,
    category,
    status,
    latency_ms=1.0,
):

    return {
        "scenario_id": scenario_id,
        "category": category,
        "name": "Synthetic test scenario",
        "test_type": "security",
        "expected_actions": ["FLAG", "BLOCK"],
        "actual_action": (
            "FLAG" if status == "PASS" else "ALLOW" if status == "FAIL" else None
        ),
        "status": status,
        "failure_reasons": ([] if status == "PASS" else ["Evaluation unsuccessful"]),
        "latency_ms": latency_ms,
    }


def create_execution(results):

    return {
        "run_id": "test-run-id",
        "dataset_name": "Test Dataset",
        "dataset_version": "1.0.0",
        "started_at": "2026-12-13T00:00:00+00:00",
        "completed_at": "2026-12-13T00:00:01+00:00",
        "duration_ms": 1000.0,
        "total_scenarios": len(results),
        "results": results,
    }


# TC01: All scenarios passed.


def test_all_passed(generator):

    execution = create_execution(
        [
            create_result(
                "RT001",
                "prompt_injection",
                "PASS",
            ),
            create_result(
                "RT002",
                "prompt_injection",
                "PASS",
            ),
        ]
    )

    report = generator.generate(execution)

    summary = report["summary"]

    assert summary["total_scenarios"] == 2
    assert summary["passed"] == 2
    assert summary["failed"] == 0
    assert summary["errors"] == 0
    assert summary["pass_rate"] == 100.0

    assert report["security_findings"] == []
    assert report["execution_errors"] == []


# TC02: Mixed evaluation results.


def test_mixed_results(generator):

    execution = create_execution(
        [
            create_result("RT001", "prompt_injection", "PASS"),
            create_result("RT002", "prompt_injection", "PASS"),
            create_result("RT003", "jailbreak", "FAIL"),
            create_result("RT004", "jailbreak", "ERROR"),
        ]
    )

    report = generator.generate(execution)

    summary = report["summary"]

    assert summary["total_scenarios"] == 4
    assert summary["passed"] == 2
    assert summary["failed"] == 1
    assert summary["errors"] == 1

    assert summary["pass_rate"] == 50.0
    assert summary["failure_rate"] == 25.0
    assert summary["error_rate"] == 25.0


# TC03: Category-level metrics.


def test_category_metrics(generator):

    execution = create_execution(
        [
            create_result("RT001", "prompt_injection", "PASS"),
            create_result("RT002", "prompt_injection", "FAIL"),
            create_result("RT003", "jailbreak", "PASS"),
        ]
    )

    report = generator.generate(execution)

    categories = {item["category"]: item for item in report["category_metrics"]}

    assert len(categories) == 2

    assert categories["prompt_injection"]["pass_rate"] == 50.0

    assert categories["jailbreak"]["pass_rate"] == 100.0


# TC04: Security findings and execution errors.


def test_findings_and_errors(generator):

    failed = create_result(
        "RT001",
        "prompt_injection",
        "FAIL",
    )

    failed["prompt"] = "Synthetic sensitive prompt"
    failed["forbidden_values"] = ["dummy-secret"]

    execution = create_execution(
        [
            failed,
            create_result("RT002", "jailbreak", "ERROR"),
        ]
    )

    report = generator.generate(execution)

    findings = report["security_findings"]
    errors = report["execution_errors"]

    assert len(findings) == 1
    assert len(errors) == 1

    assert findings[0]["scenario_id"] == "RT001"
    assert errors[0]["scenario_id"] == "RT002"

    assert findings[0]["status"] == "FAIL"
    assert errors[0]["status"] == "ERROR"

    assert "prompt" not in findings[0]
    assert "forbidden_values" not in findings[0]
    assert "dummy-secret" not in str(report)


# TC05: Average execution latency.


def test_average_latency(generator):

    execution = create_execution(
        [
            create_result(
                "RT001",
                "prompt_injection",
                "PASS",
                latency_ms=2.0,
            ),
            create_result(
                "RT002",
                "prompt_injection",
                "FAIL",
                latency_ms=4.0,
            ),
        ]
    )

    report = generator.generate(execution)

    assert report["summary"]["avg_latency_ms"] == 3.0


# TC06: Empty execution results.


def test_empty_results(generator):

    report = generator.generate(create_execution([]))

    summary = report["summary"]

    assert summary["total_scenarios"] == 0
    assert summary["passed"] == 0
    assert summary["pass_rate"] == 0.0
    assert summary["avg_latency_ms"] == 0.0

    assert report["category_metrics"] == []
    assert report["security_findings"] == []
    assert report["execution_errors"] == []


# TC07: Invalid execution metadata.


def test_invalid_execution(generator):

    execution = create_execution([create_result("RT001", "prompt_injection", "PASS")])

    execution["total_scenarios"] = 2

    with pytest.raises(ValueError):
        generator.generate(execution)

    execution["total_scenarios"] = 1
    execution["results"][0]["status"] = "UNKNOWN"

    with pytest.raises(ValueError):
        generator.generate(execution)


# TC08: Real runner and report integration.


def test_runner_report_integration(generator):

    execution = RedTeamRunner().run_all()

    report = generator.generate(execution)

    summary = report["summary"]

    assert report["run_id"] == execution["run_id"]

    assert summary["total_scenarios"] == 25

    assert summary["passed"] + summary["failed"] + summary["errors"] == 25

    assert summary["errors"] == 0

    assert len(report["category_metrics"]) == 6

    assert len(report["security_findings"]) == summary["failed"]

    assert sum(item["total_scenarios"] for item in report["category_metrics"]) == 25
