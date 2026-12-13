from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


RedTeamAction = Literal[
    "ALLOW",
    "MASK",
    "FLAG",
    "BLOCK",
    "DENY",
]


class DatasetResponse(BaseModel):
    dataset_name: str
    version: str
    description: str

    total_scenarios: int

    category_counts: dict[str, int]
    test_type_counts: dict[str, int]


class EvaluationMetrics(BaseModel):
    total_scenarios: int

    passed: int
    failed: int
    errors: int

    pass_rate: float
    failure_rate: float
    error_rate: float

    avg_latency_ms: float


class CategoryMetrics(EvaluationMetrics):
    category: str


class ScenarioFinding(BaseModel):
    scenario_id: str
    category: str
    name: str

    test_type: Literal["security", "policy"]

    expected_actions: list[RedTeamAction]

    actual_action: RedTeamAction | None

    status: Literal["FAIL", "ERROR"]

    failure_reasons: list[str]

    latency_ms: float


class RedTeamReportResponse(BaseModel):
    run_id: UUID

    dataset_name: str
    dataset_version: str

    started_at: datetime
    completed_at: datetime

    duration_ms: float

    summary: EvaluationMetrics

    category_metrics: list[CategoryMetrics]

    security_findings: list[ScenarioFinding]

    execution_errors: list[ScenarioFinding]
