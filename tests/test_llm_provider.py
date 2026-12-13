from types import SimpleNamespace
from unittest.mock import patch

import pytest

from agentguard.llm.config import LLMConfig
from agentguard.llm.exceptions import (
    LLMProviderError,
    LLMResponseError,
)
from agentguard.llm.llm_provider import LLMProvider


@pytest.fixture
def provider():
    return LLMProvider(config=LLMConfig())


def mock_response(content="AI is a technology."):

    return SimpleNamespace(
        model="ollama_chat/qwen3:1.7b",
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content),
                finish_reason="stop",
            )
        ],
        usage=SimpleNamespace(
            prompt_tokens=10,
            completion_tokens=5,
            total_tokens=15,
        ),
    )


@patch("agentguard.llm.llm_provider.completion")
def test_successful_generation(mock_completion, provider):

    mock_completion.return_value = mock_response()

    result = provider.generate("What is AI?")

    assert result["response"] == "AI is a technology."
    assert result["finish_reason"] == "stop"
    assert result["latency_ms"] >= 0

    mock_completion.assert_called_once()


@patch("agentguard.llm.llm_provider.completion")
def test_token_usage(mock_completion, provider):

    mock_completion.return_value = mock_response()

    result = provider.generate("What is AI?")

    assert result["usage"]["prompt_tokens"] == 10
    assert result["usage"]["completion_tokens"] == 5
    assert result["usage"]["total_tokens"] == 15


@patch("agentguard.llm.llm_provider.completion")
def test_empty_prompt(mock_completion, provider):

    with pytest.raises(ValueError):
        provider.generate("   ")

    mock_completion.assert_not_called()


@patch("agentguard.llm.llm_provider.completion")
def test_invalid_prompt(mock_completion, provider):

    with pytest.raises(TypeError):
        provider.generate(None)

    mock_completion.assert_not_called()


@patch("agentguard.llm.llm_provider.completion")
def test_provider_failure(mock_completion, provider):

    mock_completion.side_effect = RuntimeError("Provider unavailable")

    with pytest.raises(LLMProviderError):
        provider.generate("What is AI?")


@patch("agentguard.llm.llm_provider.completion")
def test_empty_response(mock_completion, provider):

    mock_completion.return_value = mock_response("")

    with pytest.raises(LLMResponseError):
        provider.generate("What is AI?")


@patch("agentguard.llm.llm_provider.completion")
def test_provider_configuration(mock_completion, provider):

    mock_completion.return_value = mock_response()

    provider.generate("What is AI?")

    kwargs = mock_completion.call_args.kwargs

    assert kwargs["model"] == provider.config.model
    assert kwargs["stream"] is False
    assert kwargs["think"] is False
    assert kwargs["num_retries"] == 0
    assert kwargs["max_tokens"] == 256


@patch("agentguard.llm.llm_provider.completion")
def test_missing_usage(mock_completion, provider):

    response = mock_response()
    response.usage = None

    mock_completion.return_value = response

    result = provider.generate("What is AI?")

    assert result["usage"]["total_tokens"] is None
