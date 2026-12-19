import os
from uuid import uuid4

import pytest
from sqlalchemy import delete

from agentguard.audit.audit_service import AuditService
from agentguard.audit.models import AuditEvent
from agentguard.audit.repository import AuditRepository
from agentguard.audit.schemas import AuditEventCreate
from agentguard.database.config import get_database_config
from agentguard.database.connection import get_session_factory
from agentguard.llm.config import get_llm_config


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_DB_INTEGRATION_TESTS") != "1",
        reason="Database integration tests are disabled",
    ),
]


@pytest.fixture
def request_id():
    config = get_database_config()

    if (
        config.host not in {"localhost", "127.0.0.1"}
        or config.database != "agentguard_db"
        or config.schema_name != "agentguard_audit"
    ):
        pytest.fail(
            "Committed audit tests require the local "
            "AgentGaurd development database"
        )

    test_request_id = uuid4()

    try:
        yield test_request_id

    finally:
        with get_session_factory()() as session:
            session.execute(
                delete(AuditEvent).where(
                    AuditEvent.request_id == test_request_id
                )
            )

            session.commit()


def test_committed_success_event(request_id):
    service = AuditService()

    event_id = service.record_event(
        AuditEventCreate(
            request_id=request_id,
            agent_id="customer_support",
            status="SUCCESS",
            model=get_llm_config().model,
            input_action="ALLOW",
            output_action="ALLOW",
            injection_risk_score=0,
            prompt_tokens=24,
            completion_tokens=52,
            total_tokens=76,
            http_status=200,
        )
    )

    with get_session_factory()() as session:
        repository = AuditRepository(session)

        event = repository.get_event_by_id(event_id)

        assert event is not None
        assert event.request_id == request_id
        assert event.status == "SUCCESS"
        assert event.total_tokens == 76
        assert event.created_at is not None


def test_committed_rejected_event(request_id):
    service = AuditService()

    event_id = service.record_event(
        AuditEventCreate(
            request_id=request_id,
            agent_id="customer_support",
            status="REJECTED",
            input_action="BLOCK",
            injection_risk_score=80,
            http_status=403,
            error_code="PROMPT_REJECTED",
        )
    )

    with get_session_factory()() as session:
        repository = AuditRepository(session)

        event = repository.get_event_by_id(event_id)

        assert event is not None
        assert event.status == "REJECTED"
        assert event.input_action == "BLOCK"
        assert event.total_tokens is None
        assert event.error_code == "PROMPT_REJECTED"


def test_committed_failed_event(request_id):
    service = AuditService()

    event_id = service.record_event(
        AuditEventCreate(
            request_id=request_id,
            agent_id="hr_assistant",
            status="FAILED",
            input_action="ALLOW",
            http_status=504,
            error_code="LLM_TIMEOUT",
        )
    )

    with get_session_factory()() as session:
        repository = AuditRepository(session)

        event = repository.get_event_by_id(event_id)

        assert event is not None
        assert event.status == "FAILED"
        assert event.http_status == 504
        assert event.error_code == "LLM_TIMEOUT"


def test_committed_unauthorized_agent_event(request_id):
    service = AuditService()

    event_id = service.record_event(
        AuditEventCreate(
            request_id=request_id,
            agent_id=None,
            status="REJECTED",
            http_status=403,
            error_code="UNAUTHORIZED_AGENT",
        )
    )

    with get_session_factory()() as session:
        repository = AuditRepository(session)

        event = repository.get_event_by_id(event_id)

        assert event is not None
        assert event.agent_id is None
        assert event.status == "REJECTED"
        assert event.error_code == "UNAUTHORIZED_AGENT"