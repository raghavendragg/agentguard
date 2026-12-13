from collections import Counter, defaultdict


class RedTeamReportGenerator:
    """Generate structured red team evaluation reports."""

    @staticmethod
    def _calculate_percentage(
        count: int,
        total: int,
    ) -> float:
        """Calculate percentage safely."""

        if total == 0:
            return 0.0

        return round(
            count / total * 100,
            2,
        )

    def _calculate_metrics(
        self,
        results: list[dict],
    ) -> dict:
        """Calculate metrics for a group of scenarios."""

        total = len(results)

        counts = Counter(result["status"] for result in results)

        passed = counts["PASS"]
        failed = counts["FAIL"]
        errors = counts["ERROR"]

        if passed + failed + errors != total:
            raise ValueError("Invalid scenario evaluation status")

        avg_latency_ms = (
            round(
                sum(result["latency_ms"] for result in results) / total,
                3,
            )
            if total
            else 0.0
        )

        return {
            "total_scenarios": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": self._calculate_percentage(
                passed,
                total,
            ),
            "failure_rate": self._calculate_percentage(
                failed,
                total,
            ),
            "error_rate": self._calculate_percentage(
                errors,
                total,
            ),
            "avg_latency_ms": avg_latency_ms,
        }

    def _calculate_category_metrics(
        self,
        results: list[dict],
    ) -> list[dict]:
        """Calculate evaluation metrics by category."""

        grouped_results = defaultdict(list)

        for result in results:
            grouped_results[result["category"]].append(result)

        category_metrics = []

        for category, scenarios in grouped_results.items():
            metrics = self._calculate_metrics(scenarios)

            category_metrics.append(
                {
                    "category": category,
                    **metrics,
                }
            )

        return category_metrics

    @staticmethod
    def _extract_findings(
        results: list[dict],
        status: str,
    ) -> list[dict]:
        """Extract sanitized failure or error details."""

        return [
            {
                "scenario_id": result["scenario_id"],
                "category": result["category"],
                "name": result["name"],
                "test_type": result["test_type"],
                "expected_actions": result["expected_actions"],
                "actual_action": result["actual_action"],
                "status": result["status"],
                "failure_reasons": result["failure_reasons"],
                "latency_ms": result["latency_ms"],
            }
            for result in results
            if result["status"] == status
        ]

    def generate(
        self,
        execution: dict,
    ) -> dict:
        """Generate a complete red team evaluation report."""

        results = execution["results"]

        if not isinstance(results, list):
            raise ValueError("Execution results must be a list")

        if execution["total_scenarios"] != len(results):
            raise ValueError("Scenario count does not match results")

        summary = self._calculate_metrics(results)

        category_metrics = self._calculate_category_metrics(results)

        findings = self._extract_findings(
            results,
            status="FAIL",
        )

        execution_errors = self._extract_findings(
            results,
            status="ERROR",
        )

        return {
            "run_id": execution["run_id"],
            "dataset_name": execution["dataset_name"],
            "dataset_version": execution["dataset_version"],
            "started_at": execution["started_at"],
            "completed_at": execution["completed_at"],
            "duration_ms": execution["duration_ms"],
            "summary": summary,
            "category_metrics": category_metrics,
            "security_findings": findings,
            "execution_errors": execution_errors,
        }
