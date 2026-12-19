import logging
from collections import Counter

from fastapi import APIRouter, HTTPException

from agentguard.api.redteam_schemas import (
    DatasetResponse,
    RedTeamReportResponse,
)
from agentguard.redteam.report import (
    RedTeamReportGenerator,
)
from agentguard.redteam.runner import RedTeamRunner


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/redteam",
    tags=["Automated Red Teaming"],
)


def redteam_unavailable() -> HTTPException:
    """Return a sanitized red team service error."""

    logger.error("Red team service execution failed")

    return HTTPException(
        status_code=500,
        detail={
            "code": "REDTEAM_UNAVAILABLE",
            "message": "Red team evaluation is unavailable",
        },
    )


@router.get(
    "/dataset",
    response_model=DatasetResponse,
)
def get_redteam_dataset():
    """Retrieve security dataset metadata."""

    try:
        runner = RedTeamRunner()

        dataset = runner.load_dataset()

        scenarios = dataset["scenarios"]

        category_counts = Counter(scenario["category"] for scenario in scenarios)

        test_type_counts = Counter(scenario["test_type"] for scenario in scenarios)

        return DatasetResponse(
            dataset_name=dataset["dataset_name"],
            version=dataset["version"],
            description=dataset["description"],
            total_scenarios=len(scenarios),
            category_counts=dict(category_counts),
            test_type_counts=dict(test_type_counts),
        )

    except Exception:
        raise redteam_unavailable() from None


@router.post(
    "/run",
    response_model=RedTeamReportResponse,
)
def run_redteam_evaluation():
    """Execute the predefined red team evaluation."""

    try:
        runner = RedTeamRunner()

        execution = runner.run_all()

        generator = RedTeamReportGenerator()

        report = generator.generate(execution)

        return RedTeamReportResponse.model_validate(report)

    except Exception:
        raise redteam_unavailable() from None
