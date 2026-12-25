from types import SimpleNamespace
from unittest.mock import patch

import pytest
from litellm.exceptions import RateLimitError

from agentguard.llm.config import LLMConfig
from agentguard.llm.exceptions import (
    LLMConnectionError,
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


@pytest.fixture
def groq_provider():
    return LLMProvider(
        config=LLMConfig(
            provider="groq",
            model="groq/openai/gpt-oss-20b",
            api_key="gsk_fake_test_key",
            max_tokens=1024,
            timeout=60,
            reasoning_effort="low",
        )
    )


@patch("agentguard.llm.llm_provider.completion")
def test_ollama_provider_specific_parameters(
    mock_completion,
    provider,
):
    mock_completion.return_value = mock_response()

    provider.generate("What is AI?")

    kwargs = mock_completion.call_args.kwargs

    assert kwargs["api_base"] == "http://localhost:11434"
    assert kwargs["think"] is False

    assert "api_key" not in kwargs
    assert "reasoning_effort" not in kwargs


@patch("agentguard.llm.llm_provider.completion")
def test_groq_provider_specific_parameters(
    mock_completion,
    groq_provider,
):
    response = mock_response()
    response.model = "openai/gpt-oss-20b"

    mock_completion.return_value = response

    groq_provider.generate("What is AI?")

    kwargs = mock_completion.call_args.kwargs

    assert kwargs["model"] == "groq/openai/gpt-oss-20b"
    assert kwargs["api_key"] == "gsk_fake_test_key"
    assert kwargs["reasoning_effort"] == "low"

    assert kwargs["max_tokens"] == 1024
    assert kwargs["timeout"] == 60
    assert kwargs["temperature"] == 0.2
    assert kwargs["stream"] is False
    assert kwargs["num_retries"] == 0

    assert "api_base" not in kwargs
    assert "think" not in kwargs

    mock_completion.assert_called_once()


@patch("agentguard.llm.llm_provider.completion")
def test_groq_response_processing(
    mock_completion,
    groq_provider,
):
    response = mock_response("AI enables machines to perform intelligent tasks.")

    response.model = "openai/gpt-oss-20b"

    response.choices[0].message.reasoning_content = "Internal reasoning metadata"

    mock_completion.return_value = response

    result = groq_provider.generate("What is AI?")

    assert result["model"] == "openai/gpt-oss-20b"

    assert result["response"] == ("AI enables machines to perform intelligent tasks.")

    assert result["finish_reason"] == "stop"
    assert result["usage"]["prompt_tokens"] == 10
    assert result["usage"]["completion_tokens"] == 5
    assert result["usage"]["total_tokens"] == 15
    assert result["latency_ms"] >= 0

    assert "reasoning_content" not in result
    assert "Internal reasoning metadata" not in str(result)


@patch("agentguard.llm.llm_provider.completion")
def test_groq_rate_limit_error(
    mock_completion,
    groq_provider,
):
    mock_completion.side_effect = RateLimitError(
        message="Sensitive provider error details",
        llm_provider="groq",
        model="openai/gpt-oss-20b",
    )

    with pytest.raises(LLMConnectionError) as exc:
        groq_provider.generate("What is AI?")

    assert str(exc.value) == ("LLM provider rate limit exceeded")

    assert "Sensitive provider error details" not in str(exc.value)

    mock_completion.assert_called_once()
