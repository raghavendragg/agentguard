import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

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
from agentguard.database.connection import get_session_factory


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_DB_INTEGRATION_TESTS") != "1",
        reason="Database integration tests are disabled",
    ),
]


@pytest.fixture
def repository():
    with get_session_factory()() as session:
        try:
            yield AuditRepository(session)
        finally:
            session.rollback()


@pytest.fixture
def test_agent_id():
    return f"integration_test_{uuid4().hex}"


def build_event(
    agent_id,
    request_id=None,
    status=AuditStatus.SUCCESS,
    created_at=None,
):
    event = AuditEvent(
        request_id=request_id or uuid4(),
        agent_id=agent_id,
        event_type=AuditEventType.GATEWAY_CHAT,
        status=status,
        input_action=(
            InputAction.BLOCK if status == AuditStatus.REJECTED else InputAction.ALLOW
        ),
        output_action=(OutputAction.ALLOW if status == AuditStatus.SUCCESS else None),
        http_status=(403 if status == AuditStatus.REJECTED else 200),
        error_code=("PROMPT_REJECTED" if status == AuditStatus.REJECTED else None),
    )

    if created_at is not None:
        event.created_at = created_at

    return event


def test_create_and_retrieve_event(
    repository,
    test_agent_id,
):
    event = build_event(test_agent_id)

    saved_event = repository.create_event(event)

    assert saved_event.event_id is not None
    assert saved_event.created_at is not None

    repository.session.expire_all()

    result = repository.get_event_by_id(saved_event.event_id)

    assert result is not None
    assert result.agent_id == test_agent_id
    assert result.status == AuditStatus.SUCCESS


def test_request_id_correlation(
    repository,
    test_agent_id,
):
    request_id = uuid4()

    for _ in range(2):
        repository.create_event(
            build_event(
                agent_id=test_agent_id,
                request_id=request_id,
            )
        )

    results = repository.get_events_by_request_id(request_id)

    assert len(results) == 2

    assert all(event.request_id == request_id for event in results)


def test_filter_events_by_agent(
    repository,
    test_agent_id,
):
    repository.create_event(build_event(test_agent_id))

    repository.create_event(build_event(f"other_{uuid4().hex}"))

    results = repository.list_events(
        filters=AuditFilters(
            agent_id=test_agent_id,
        )
    )

    assert len(results) == 1
    assert results[0].agent_id == test_agent_id


def test_filter_events_by_status(
    repository,
    test_agent_id,
):
    repository.create_event(
        build_event(
            test_agent_id,
            status=AuditStatus.SUCCESS,
        )
    )

    repository.create_event(
        build_event(
            test_agent_id,
            status=AuditStatus.REJECTED,
        )
    )

    results = repository.list_events(
        filters=AuditFilters(
            agent_id=test_agent_id,
            status=AuditStatus.REJECTED,
        )
    )

    assert len(results) == 1
    assert results[0].status == AuditStatus.REJECTED


def test_paginated_audit_events(
    repository,
    test_agent_id,
):
    for _ in range(5):
        repository.create_event(build_event(test_agent_id))

    filters = AuditFilters(
        agent_id=test_agent_id,
    )

    first_page = repository.list_events(
        filters=filters,
        pagination=AuditPagination(
            limit=2,
            offset=0,
        ),
    )

    second_page = repository.list_events(
        filters=filters,
        pagination=AuditPagination(
            limit=2,
            offset=2,
        ),
    )

    assert len(first_page) == 2
    assert len(second_page) == 2

    first_ids = {event.event_id for event in first_page}

    second_ids = {event.event_id for event in second_page}

    assert first_ids.isdisjoint(second_ids)


def test_count_filtered_events(
    repository,
    test_agent_id,
):
    for _ in range(3):
        repository.create_event(build_event(test_agent_id))

    result = repository.count_events(
        filters=AuditFilters(
            agent_id=test_agent_id,
        )
    )

    assert result == 3


def test_filter_by_time_range(
    repository,
    test_agent_id,
):
    start = datetime.now(UTC)
    end = start + timedelta(hours=1)

    timestamps = [
        start - timedelta(seconds=1),
        start,
        start + timedelta(minutes=30),
        end,
    ]

    for timestamp in timestamps:
        repository.create_event(
            build_event(
                test_agent_id,
                created_at=timestamp,
            )
        )

    results = repository.list_events(
        filters=AuditFilters(
            agent_id=test_agent_id,
            start_time=start,
            end_time=end,
        )
    )

    assert len(results) == 2

    assert all(start <= event.created_at < end for event in results)


def test_database_rejects_invalid_risk_score(
    repository,
    test_agent_id,
):
    event = build_event(test_agent_id)

    event.injection_risk_score = 150

    with pytest.raises(IntegrityError):
        repository.create_event(event)


def test_database_rejects_negative_tokens(
    repository,
    test_agent_id,
):
    event = build_event(test_agent_id)

    event.total_tokens = -10

    with pytest.raises(IntegrityError):
        repository.create_event(event)


def test_database_rejects_invalid_status(
    repository,
    test_agent_id,
):
    event = build_event(test_agent_id)

    event.status = "INVALID"

    with pytest.raises(IntegrityError):
        repository.create_event(event)
