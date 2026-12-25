import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from agentguard.api.monitoring_schemas import (
    AgentUsageResponse,
    DailyTrendResponse,
    ModelUsageResponse,
    MonitoringSummaryResponse,
)
from agentguard.database.connection import get_db
from agentguard.monitoring.cost_calculator import CostCalculator
from agentguard.monitoring.usage_service import UsageMonitoringService

logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/monitoring",
    tags=["Usage and Cost Monitoring"],
)


DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


def monitoring_unavailable() -> HTTPException:
    """Return a sanitized monitoring error."""

    logger.error("Monitoring database query failed")

    return HTTPException(
        status_code=503,
        detail={
            "code": "MONITORING_UNAVAILABLE",
            "message": "Monitoring data is unavailable",
        },
    )


@router.get(
    "/summary",
    response_model=MonitoringSummaryResponse,
)
def get_monitoring_summary(
    session: DatabaseSession,
):
    """Retrieve overall usage, security and cost metrics."""

    try:
        service = UsageMonitoringService(session)
        calculator = CostCalculator()

        usage = service.get_summary()
        security = service.get_security_summary()

        if calculator.config.mode == "local":
            cost = calculator.calculate(
                prompt_tokens=usage["total_prompt_tokens"],
                completion_tokens=usage["total_completion_tokens"],
            )

        else:
            model_usage = service.get_model_usage()

            cost = calculator.calculate_model_usage(
                model_usage,
            )

        return {
            "usage": usage,
            "security": security,
            "cost": cost,
        }

    except SQLAlchemyError:
        raise monitoring_unavailable() from None


@router.get(
    "/agents",
    response_model=list[AgentUsageResponse],
)
def get_agent_usage(
    session: DatabaseSession,
):
    """Retrieve agent-level usage and estimated costs."""

    try:
        service = UsageMonitoringService(session)
        calculator = CostCalculator()

        usage_records = service.get_agent_usage()

        if calculator.config.mode == "simulated" and usage_records:
            agent_model_records = service.get_agent_model_usage()

        else:
            agent_model_records = []

        return calculator.enrich_agent_usage(
            agent_records=usage_records,
            agent_model_records=agent_model_records,
        )

    except SQLAlchemyError:
        raise monitoring_unavailable() from None


@router.get(
    "/models",
    response_model=list[ModelUsageResponse],
)
def get_model_usage(
    session: DatabaseSession,
):
    """Retrieve model-level usage and estimated costs."""

    try:
        service = UsageMonitoringService(session)
        calculator = CostCalculator()

        usage_records = service.get_model_usage()

        return calculator.enrich_usage(usage_records)

    except SQLAlchemyError:
        raise monitoring_unavailable() from None


@router.get(
    "/trends",
    response_model=list[DailyTrendResponse],
)
def get_daily_trends(
    session: DatabaseSession,
    days: Annotated[
        int,
        Query(
            ge=1,
            le=90,
            description="Number of UTC calendar days",
        ),
    ] = 7,
):
    """Retrieve daily gateway usage trends."""

    try:
        service = UsageMonitoringService(session)

        return service.get_daily_trends(days=days)

    except SQLAlchemyError:
        raise monitoring_unavailable() from None
