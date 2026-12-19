import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from agentguard.api.audit_schemas import (
    AuditEventResponse,
    AuditEventsResponse,
    RequestAuditResponse,
)
from agentguard.audit.enums import (
    AuditStatus,
    InputAction,
    OutputAction,
)
from agentguard.audit.filters import (
    AuditFilters,
    AuditPagination,
)
from agentguard.audit.repository import AuditRepository
from agentguard.database.connection import get_db


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/audit",
    tags=["Audit Logs"],
)


DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


def audit_unavailable():

    logger.error("Audit database query failed")

    return HTTPException(
        status_code=503,
        detail={
            "code": "AUDIT_READ_UNAVAILABLE",
            "message": "Audit records are unavailable",
        },
    )


@router.get(
    "/events",
    response_model=AuditEventsResponse,
)
def get_audit_events(
    session: DatabaseSession,
    agent_id: Annotated[
        str | None,
        Query(min_length=1, max_length=100),
    ] = None,
    status: AuditStatus | None = None,
    input_action: InputAction | None = None,
    output_action: OutputAction | None = None,
    limit: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 20,
    offset: Annotated[
        int,
        Query(ge=0),
    ] = 0,
):

    filters = AuditFilters(
        agent_id=agent_id,
        status=status,
        input_action=input_action,
        output_action=output_action,
    )

    pagination = AuditPagination(
        limit=limit,
        offset=offset,
    )

    repository = AuditRepository(session)

    try:
        events = repository.list_events(
            filters=filters,
            pagination=pagination,
        )

        total = repository.count_events(
            filters=filters,
        )

        return AuditEventsResponse(
            items=[AuditEventResponse.model_validate(event) for event in events],
            total=total,
            limit=limit,
            offset=offset,
            has_more=offset + len(events) < total,
        )

    except SQLAlchemyError:
        raise audit_unavailable() from None


@router.get(
    "/requests/{request_id}",
    response_model=RequestAuditResponse,
)
def get_request_audit_events(
    request_id: UUID,
    session: DatabaseSession,
    limit: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 20,
    offset: Annotated[
        int,
        Query(ge=0),
    ] = 0,
):

    repository = AuditRepository(session)

    pagination = AuditPagination(
        limit=limit,
        offset=offset,
    )

    try:
        events = repository.get_events_by_request_id(
            request_id=request_id,
            pagination=pagination,
        )

        return RequestAuditResponse(
            request_id=request_id,
            items=[AuditEventResponse.model_validate(event) for event in events],
            limit=limit,
            offset=offset,
            has_more=len(events) == limit,
        )

    except SQLAlchemyError:
        raise audit_unavailable() from None
