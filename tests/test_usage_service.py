from datetime import timedelta
from unittest.mock import MagicMock

import pytest

from agentguard.monitoring.usage_service import (
    UsageMonitoringService,
)


@pytest.fixture
def dependencies():
    session = MagicMock()
    service = UsageMonitoringService(session)

    return service, session


def mock_single_row(session, row):
    session.execute.return_value.mappings.return_value.one.return_value = row


def mock_multiple_rows(session, rows):
    session.execute.return_value.mappings.return_value.all.return_value = rows


# TC01: Overall usage summary.


def test_get_summary(dependencies):
    service, session = dependencies

    expected = {
        "total_requests": 10,
        "successful_requests": 7,
        "rejected_requests": 2,
        "failed_requests": 1,
        "total_tokens": 500,
    }

    mock_single_row(session, expected)

    result = service.get_summary()

    assert result == expected
    session.execute.assert_called_once()


# TC02: Agent-level usage.


def test_get_agent_usage(dependencies):
    service, session = dependencies

    expected = [
        {
            "agent_id": "customer_support",
            "total_requests": 5,
            "total_tokens": 300,
        }
    ]

    mock_multiple_rows(session, expected)

    result = service.get_agent_usage()

    assert result == expected
    session.execute.assert_called_once()


# TC03: Model-level usage.


def test_get_model_usage(dependencies):
    service, session = dependencies

    expected = [
        {
            "model": "ollama_chat/qwen3:1.7b",
            "total_tokens": 500,
        }
    ]

    mock_multiple_rows(session, expected)

    result = service.get_model_usage()

    assert result == expected
    session.execute.assert_called_once()


# TC04: Daily trends and bound parameters.


def test_get_daily_trends(dependencies):
    service, session = dependencies

    mock_multiple_rows(session, [])

    result = service.get_daily_trends(days=7)

    assert result == []

    session.execute.assert_called_once()

    params = session.execute.call_args.args[1]

    start_time = params["start_time"]
    end_time = params["end_time"]

    assert start_time.hour == 0
    assert start_time.minute == 0
    assert start_time.utcoffset() == timedelta(0)

    assert (end_time.date() - start_time.date()).days == 6

    assert start_time <= end_time


# TC05: Invalid date range.


def test_invalid_days(dependencies):
    service, session = dependencies

    for days in (0, -1, 91, True, "7"):
        with pytest.raises(ValueError):
            service.get_daily_trends(days=days)

    session.execute.assert_not_called()


# TC06: Security monitoring.


def test_get_security_summary(dependencies):
    service, session = dependencies

    expected = {
        "blocked_requests": 3,
        "flagged_requests": 2,
        "masked_input_requests": 4,
        "masked_output_requests": 1,
    }

    mock_single_row(session, expected)

    result = service.get_security_summary()

    assert result == expected
    session.execute.assert_called_once()


# TC07: Agent and model usage.


def test_get_agent_model_usage(dependencies):
    service, session = dependencies

    expected = [
        {
            "agent_id": "customer_support",
            "model": "ollama_chat/qwen3:1.7b",
            "prompt_tokens": 100,
            "completion_tokens": 200,
            "total_tokens": 300,
        }
    ]

    mock_multiple_rows(session, expected)

    result = service.get_agent_model_usage()

    assert result == expected
    session.execute.assert_called_once()


# TC08: Empty result handling.


def test_empty_agent_usage(dependencies):
    service, session = dependencies

    mock_multiple_rows(session, [])

    result = service.get_agent_usage()

    assert result == []
