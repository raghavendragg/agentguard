from datetime import UTC, datetime
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy.dialects import postgresql

from agentguard.audit.enums import (
    AuditEventType,
    AuditStatus,
    InputAction,
    OutputAction,
)
from agentguard.audit.filters import (
    AuditFilters,
    AuditPagination,
)
from agentguard.audit.models import AuditEvent
from agentguard.audit.repository import AuditRepository


@pytest.fixture
def mock_session():
    return MagicMock()


@pytest.fixture
def repository(mock_session):
    return AuditRepository(mock_session)


@pytest.fixture
def audit_event():
    return AuditEvent(
        request_id=uuid4(),
        agent_id="customer_support",
        event_type=AuditEventType.GATEWAY_CHAT,
        status=AuditStatus.SUCCESS,
        input_action=InputAction.ALLOW,
        output_action=OutputAction.ALLOW,
        http_status=200,
    )


def compile_statement(statement):
    return statement.compile(dialect=postgresql.dialect())


# ==========================================
# Filter and pagination tests
# ==========================================


def test_default_filters():
    filters = AuditFilters()

    assert filters.agent_id is None
    assert filters.status is None
    assert filters.start_time is None


def test_invalid_status():
    with pytest.raises(ValidationError):
        AuditFilters(status="INVALID")


def test_invalid_time_range():
    with pytest.raises(ValidationError):
        AuditFilters(
            start_time=datetime(2026, 12, 14, tzinfo=UTC),
            end_time=datetime(2026, 12, 13, tzinfo=UTC),
        )


def test_timezone_required():
    with pytest.raises(ValidationError):
        AuditFilters(
            start_time=datetime(2026, 12, 13),
        )


def test_default_pagination():
    pagination = AuditPagination()

    assert pagination.limit == 50
    assert pagination.offset == 0


def test_invalid_pagination_limit():
    with pytest.raises(ValidationError):
        AuditPagination(limit=101)


def test_invalid_pagination_offset():
    with pytest.raises(ValidationError):
        AuditPagination(offset=-1)


# ==========================================
# Repository operation tests
# ==========================================


def test_create_event(
    repository,
    mock_session,
    audit_event,
):
    result = repository.create_event(audit_event)

    assert result is audit_event

    mock_session.add.assert_called_once_with(audit_event)
    mock_session.flush.assert_called_once()

    mock_session.commit.assert_not_called()
    mock_session.rollback.assert_not_called()


def test_get_event_by_id(
    repository,
    mock_session,
    audit_event,
):
    event_id = uuid4()

    mock_session.get.return_value = audit_event

    result = repository.get_event_by_id(event_id)

    assert result is audit_event

    mock_session.get.assert_called_once_with(
        AuditEvent,
        event_id,
    )


def test_event_not_found(
    repository,
    mock_session,
):
    mock_session.get.return_value = None

    result = repository.get_event_by_id(uuid4())

    assert result is None


def test_get_events_by_request_id(
    repository,
    mock_session,
    audit_event,
):
    mock_session.scalars.return_value.all.return_value = [audit_event]

    result = repository.get_events_by_request_id(audit_event.request_id)

    assert result == [audit_event]

    statement = mock_session.scalars.call_args.args[0]
    compiled = compile_statement(statement)

    assert "WHERE" in str(compiled)
    assert "request_id" in str(compiled)
    assert audit_event.request_id in compiled.params.values()


def test_list_events(
    repository,
    mock_session,
    audit_event,
):
    mock_session.scalars.return_value.all.return_value = [audit_event]

    result = repository.list_events()

    assert result == [audit_event]

    mock_session.scalars.assert_called_once()


def test_list_events_with_filters(
    repository,
    mock_session,
):
    mock_session.scalars.return_value.all.return_value = []

    filters = AuditFilters(
        agent_id="customer_support",
        status=AuditStatus.REJECTED,
        input_action=InputAction.BLOCK,
    )

    repository.list_events(filters=filters)

    statement = mock_session.scalars.call_args.args[0]
    compiled = compile_statement(statement)

    values = compiled.params.values()

    assert "customer_support" in values
    assert "REJECTED" in values
    assert "BLOCK" in values


def test_list_events_with_pagination(
    repository,
    mock_session,
):
    mock_session.scalars.return_value.all.return_value = []

    repository.list_events(
        pagination=AuditPagination(
            limit=10,
            offset=20,
        )
    )

    statement = mock_session.scalars.call_args.args[0]
    compiled = compile_statement(statement)

    assert "LIMIT" in str(compiled)
    assert "OFFSET" in str(compiled)

    assert 10 in compiled.params.values()
    assert 20 in compiled.params.values()


def test_count_events(
    repository,
    mock_session,
):
    mock_session.execute.return_value.scalar_one.return_value = 25

    result = repository.count_events()

    assert result == 25


def test_count_events_with_filters(
    repository,
    mock_session,
):
    mock_session.execute.return_value.scalar_one.return_value = 5

    result = repository.count_events(
        AuditFilters(
            status=AuditStatus.REJECTED,
        )
    )

    assert result == 5

    statement = mock_session.execute.call_args.args[0]
    compiled = compile_statement(statement)

    assert "REJECTED" in compiled.params.values()


def test_empty_audit_results(
    repository,
    mock_session,
):
    mock_session.scalars.return_value.all.return_value = []

    assert repository.list_events() == []
