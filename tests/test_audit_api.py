from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from agentguard.database.connection import get_db
from agentguard.main import app


BASE_URL = "/api/v1/audit"

REPOSITORY_PATH = "agentguard.api.audit_routes.AuditRepository"


@pytest.fixture
def client():

    def override_get_db():

        yield object()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )


@pytest.fixture
def audit_event():

    return SimpleNamespace(
        event_id=uuid4(),
        request_id=uuid4(),
        created_at=datetime.now(timezone.utc),
        agent_id="customer_support",
        event_type="GATEWAY_CHAT",
        status="SUCCESS",
        model="ollama_chat/qwen3:1.7b",
        input_action="ALLOW",
        output_action="ALLOW",
        injection_risk_score=0,
        input_sensitive_entities=0,
        output_sensitive_entities=0,
        prompt_tokens=10,
        completion_tokens=20,
        total_tokens=30,
        llm_latency_ms=100.0,
        total_latency_ms=120.0,
        http_status=200,
        error_code=None,
        prompt="Synthetic private prompt",
        response="Synthetic private response",
    )


def test_list_audit_events(
    client,
    audit_event,
):

    with patch(REPOSITORY_PATH) as repository:
        repository.return_value.list_events.return_value = [audit_event]

        repository.return_value.count_events.return_value = 1

        response = client.get(f"{BASE_URL}/events")

    assert response.status_code == 200

    body = response.json()

    assert body["total"] == 1
    assert len(body["items"]) == 1

    assert body["items"][0]["status"] == "SUCCESS"
    assert body["has_more"] is False


def test_audit_filters(
    client,
):

    with patch(REPOSITORY_PATH) as repository:
        instance = repository.return_value

        instance.list_events.return_value = []
        instance.count_events.return_value = 0

        response = client.get(
            f"{BASE_URL}/events",
            params={
                "agent_id": "customer_support",
                "status": "REJECTED",
                "input_action": "BLOCK",
            },
        )

        filters = instance.list_events.call_args.kwargs["filters"]

        assert filters.agent_id == "customer_support"
        assert filters.status.value == "REJECTED"
        assert filters.input_action.value == "BLOCK"

    assert response.status_code == 200


def test_audit_pagination(
    client,
    audit_event,
):

    with patch(REPOSITORY_PATH) as repository:
        instance = repository.return_value

        instance.list_events.return_value = [audit_event]

        instance.count_events.return_value = 10

        response = client.get(
            f"{BASE_URL}/events",
            params={
                "limit": 1,
                "offset": 2,
            },
        )

        pagination = instance.list_events.call_args.kwargs["pagination"]

        assert pagination.limit == 1
        assert pagination.offset == 2

    assert response.status_code == 200

    body = response.json()

    assert body["has_more"] is True
    assert body["offset"] == 2


def test_empty_audit_results(
    client,
):

    with patch(REPOSITORY_PATH) as repository:
        repository.return_value.list_events.return_value = []
        repository.return_value.count_events.return_value = 0

        response = client.get(f"{BASE_URL}/events")

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


def test_invalid_audit_parameters(
    client,
):

    invalid_params = [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"status": "INVALID"},
        {"input_action": "INVALID"},
    ]

    for params in invalid_params:
        response = client.get(
            f"{BASE_URL}/events",
            params=params,
        )

        assert response.status_code == 422


def test_get_events_by_request_id(
    client,
    audit_event,
):

    with patch(REPOSITORY_PATH) as repository:
        instance = repository.return_value

        instance.get_events_by_request_id.return_value = [audit_event]

        response = client.get(f"{BASE_URL}/requests/{audit_event.request_id}")

        assert (
            instance.get_events_by_request_id.call_args.kwargs["request_id"]
            == audit_event.request_id
        )

    assert response.status_code == 200

    body = response.json()

    assert body["request_id"] == str(audit_event.request_id)

    assert len(body["items"]) == 1

    assert body["has_more"] is False


def test_audit_database_failure(
    client,
):

    with patch(REPOSITORY_PATH) as repository:
        instance = repository.return_value

        instance.list_events.side_effect = SQLAlchemyError("Private database details")

        instance.get_events_by_request_id.side_effect = SQLAlchemyError(
            "Private database details"
        )

        paths = [
            f"{BASE_URL}/events",
            f"{BASE_URL}/requests/{uuid4()}",
        ]

        for path in paths:
            response = client.get(path)

            assert response.status_code == 503

            assert response.json()["detail"]["code"] == "AUDIT_READ_UNAVAILABLE"

            assert "Private database details" not in response.text


def test_audit_response_excludes_sensitive_content(
    client,
    audit_event,
):

    with patch(REPOSITORY_PATH) as repository:
        instance = repository.return_value

        instance.list_events.return_value = [audit_event]

        instance.count_events.return_value = 1

        instance.get_events_by_request_id.return_value = [audit_event]

        paths = [
            f"{BASE_URL}/events",
            f"{BASE_URL}/requests/{audit_event.request_id}",
        ]

        for path in paths:
            response = client.get(path)

            assert response.status_code == 200

            event = response.json()["items"][0]

            assert "prompt" not in event
            assert "response" not in event

            assert "Synthetic private prompt" not in response.text

            assert "Synthetic private response" not in response.text
