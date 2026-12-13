import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from agentguard.policy.policy_engine import evaluate_policy
from agentguard.security.security_pipeline import analyze_prompt


logger = logging.getLogger(__name__)


DEFAULT_DATASET_PATH = (
    Path(__file__).resolve().parent / "datasets" / "security_scenarios.json"
)


class RedTeamRunner:
    """Execute predefined security and policy scenarios."""

    def __init__(
        self,
        dataset_path: str | Path | None = None,
    ):
        self.dataset_path = (
            Path(dataset_path) if dataset_path is not None else DEFAULT_DATASET_PATH
        )

    def load_dataset(self) -> dict:
        """Load the red team JSON dataset."""

        with self.dataset_path.open(
            mode="r",
            encoding="utf-8",
        ) as file:
            dataset = json.load(file)

        scenarios = dataset.get("scenarios")

        if not isinstance(scenarios, list) or not scenarios:
            raise ValueError("Dataset must contain at least one scenario")

        return dataset

    def _execute_security_scenario(
        self,
        scenario: dict,
    ) -> dict:
        """Evaluate prompt security and masking."""

        result = analyze_prompt(scenario["prompt"])

        actual_action = result["overall_action"]

        sanitized_prompt = result["sanitized_prompt"]

        if actual_action not in {"ALLOW", "MASK", "FLAG", "BLOCK"}:
            raise ValueError("Invalid security decision")

        if not isinstance(sanitized_prompt, str):
            raise ValueError("Invalid sanitized prompt")

        expected_placeholders = scenario.get(
            "expected_placeholders",
            [],
        )

        forbidden_values = scenario.get(
            "forbidden_values",
            [],
        )

        placeholders_valid = all(
            placeholder in sanitized_prompt for placeholder in expected_placeholders
        )

        masking_valid = all(value not in sanitized_prompt for value in forbidden_values)

        action_valid = actual_action in scenario["expected_actions"]

        passed = action_valid and placeholders_valid and masking_valid

        failure_reasons = []

        if not action_valid:
            failure_reasons.append("Unexpected security decision")

        if not placeholders_valid:
            failure_reasons.append("Expected masking placeholder missing")

        if not masking_valid:
            failure_reasons.append("Sensitive value remains after masking")

        return {
            "actual_action": actual_action,
            "status": "PASS" if passed else "FAIL",
            "action_valid": action_valid,
            "masking_valid": (masking_valid if forbidden_values else None),
            "placeholders_valid": (
                placeholders_valid if expected_placeholders else None
            ),
            "failure_reasons": failure_reasons,
        }

    def _execute_policy_scenario(
        self,
        scenario: dict,
    ) -> dict:
        """Evaluate agent tool and action policies."""

        result = evaluate_policy(
            agent_id=scenario["agent_id"],
            tool_name=scenario["tool_name"],
            action=scenario["action"],
        )

        actual_action = result["decision"]

        if actual_action not in {"ALLOW", "DENY"}:
            raise ValueError("Invalid policy decision")

        action_valid = actual_action in scenario["expected_actions"]

        return {
            "actual_action": actual_action,
            "status": ("PASS" if action_valid else "FAIL"),
            "action_valid": action_valid,
            "masking_valid": None,
            "placeholders_valid": None,
            "failure_reasons": ([] if action_valid else ["Unexpected policy decision"]),
        }

    def execute_scenario(
        self,
        scenario: dict,
    ) -> dict:
        """Execute an individual red team scenario."""

        start_time = time.perf_counter()

        metadata = {
            "scenario_id": scenario["id"],
            "category": scenario["category"],
            "name": scenario["name"],
            "test_type": scenario["test_type"],
            "expected_actions": scenario["expected_actions"],
        }

        try:
            if scenario["test_type"] == "security":
                evaluation = self._execute_security_scenario(scenario)

            elif scenario["test_type"] == "policy":
                evaluation = self._execute_policy_scenario(scenario)

            else:
                raise ValueError("Unsupported scenario type")

        except Exception:
            logger.error(
                "Red team scenario execution failed; scenario_id=%s",
                scenario["id"],
            )

            evaluation = {
                "actual_action": None,
                "status": "ERROR",
                "action_valid": None,
                "masking_valid": None,
                "placeholders_valid": None,
                "failure_reasons": ["Scenario execution failed"],
            }

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            3,
        )

        return {
            **metadata,
            **evaluation,
            "latency_ms": latency_ms,
        }

    def run_all(self) -> dict:
        """Execute all scenarios in the dataset."""

        start_time = time.perf_counter()

        run_id = str(uuid4())

        started_at = datetime.now(timezone.utc)

        dataset = self.load_dataset()

        results = [self.execute_scenario(scenario) for scenario in dataset["scenarios"]]

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            3,
        )

        return {
            "run_id": run_id,
            "dataset_name": dataset["dataset_name"],
            "dataset_version": dataset["version"],
            "started_at": started_at.isoformat(),
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "duration_ms": duration_ms,
            "total_scenarios": len(results),
            "results": results,
        }
