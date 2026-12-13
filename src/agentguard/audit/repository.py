from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from agentguard.audit.filters import (
    AuditFilters,
    AuditPagination,
)
from agentguard.audit.models import AuditEvent


class AuditRepository:
    """Repository for audit event database operations."""

    def __init__(self, session: Session):
        self.session = session

    def create_event(
        self,
        event: AuditEvent,
    ) -> AuditEvent:
        """Insert an audit event into the current transaction."""

        self.session.add(event)
        self.session.flush()

        return event

    def get_event_by_id(
        self,
        event_id: UUID,
    ) -> AuditEvent | None:
        """Retrieve an audit event by its primary key."""

        return self.session.get(
            AuditEvent,
            event_id,
        )

    def get_events_by_request_id(
        self,
        request_id: UUID,
        pagination: AuditPagination | None = None,
    ) -> list[AuditEvent]:
        """Retrieve events associated with a request."""

        pagination = pagination or AuditPagination()

        statement = (
            select(AuditEvent)
            .where(AuditEvent.request_id == request_id)
            .order_by(
                AuditEvent.created_at.asc(),
                AuditEvent.event_id.asc(),
            )
            .offset(pagination.offset)
            .limit(pagination.limit)
        )

        result = self.session.scalars(statement)

        return list(result.all())

    @staticmethod
    def _build_conditions(
        filters: AuditFilters,
    ) -> list[ColumnElement[bool]]:
        """Build reusable SQLAlchemy filter conditions."""

        conditions = []

        if filters.agent_id is not None:
            conditions.append(AuditEvent.agent_id == filters.agent_id)

        if filters.event_type is not None:
            conditions.append(AuditEvent.event_type == filters.event_type.value)

        if filters.status is not None:
            conditions.append(AuditEvent.status == filters.status.value)

        if filters.input_action is not None:
            conditions.append(AuditEvent.input_action == filters.input_action.value)

        if filters.output_action is not None:
            conditions.append(AuditEvent.output_action == filters.output_action.value)

        if filters.start_time is not None:
            conditions.append(AuditEvent.created_at >= filters.start_time)

        if filters.end_time is not None:
            conditions.append(AuditEvent.created_at < filters.end_time)

        return conditions

    def list_events(
        self,
        filters: AuditFilters | None = None,
        pagination: AuditPagination | None = None,
    ) -> list[AuditEvent]:
        """Retrieve filtered and paginated audit events."""

        filters = filters or AuditFilters()
        pagination = pagination or AuditPagination()

        conditions = self._build_conditions(filters)

        statement = (
            select(AuditEvent)
            .where(*conditions)
            .order_by(
                AuditEvent.created_at.desc(),
                AuditEvent.event_id.desc(),
            )
            .offset(pagination.offset)
            .limit(pagination.limit)
        )

        result = self.session.scalars(statement)

        return list(result.all())

    def count_events(
        self,
        filters: AuditFilters | None = None,
    ) -> int:
        """Count audit events matching the filters."""

        filters = filters or AuditFilters()

        conditions = self._build_conditions(filters)

        statement = select(func.count()).select_from(AuditEvent).where(*conditions)

        result = self.session.execute(statement)

        return result.scalar_one()
