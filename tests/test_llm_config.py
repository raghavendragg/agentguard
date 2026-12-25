import pytest
from pydantic import ValidationError

from agentguard.llm.config import (
    LLMConfig,
    get_llm_config,
)

GROQ_MODEL = "groq/openai/gpt-oss-20b"
FAKE_API_KEY = "gsk_fake_test_key"


@pytest.fixture(autouse=True)
def clear_llm_environment(monkeypatch):
    """Isolate tests from real environment configuration."""

    variables = [
        "LLM_PROVIDER",
        "LLM_MODEL",
        "LLM_API_BASE",
        "LLM_TEMPERATURE",
        "LLM_MAX_TOKENS",
        "LLM_TIMEOUT",
        "LLM_THINK",
        "LLM_REASONING_EFFORT",
        "GROQ_API_KEY",
    ]

    for variable in variables:
        monkeypatch.delenv(
            variable,
            raising=False,
        )


def test_default_local_configuration():
    config = get_llm_config()

    assert config.provider == "ollama"
    assert config.model == "ollama_chat/qwen3:1.7b"
    assert config.api_base == "http://localhost:11434"
    assert config.api_key is None
    assert config.max_tokens == 256
    assert config.timeout == 120
    assert config.think is False


def test_valid_groq_configuration():
    config = LLMConfig(
        provider="groq",
        model=GROQ_MODEL,
        api_key=FAKE_API_KEY,
        max_tokens=1024,
        timeout=60,
    )

    assert config.provider == "groq"
    assert config.model == GROQ_MODEL
    assert config.api_base is None
    assert config.think is False
    assert config.reasoning_effort == "low"

    assert config.api_key.get_secret_value() == FAKE_API_KEY


def test_missing_groq_api_key():
    with pytest.raises(
        ValidationError,
        match="GROQ_API_KEY is required",
    ):
        LLMConfig(
            provider="groq",
            model=GROQ_MODEL,
        )


def test_unsupported_provider():
    with pytest.raises(ValidationError):
        LLMConfig(
            provider="unsupported",
        )


@pytest.mark.parametrize(
    "provider,model",
    [
        (
            "ollama",
            GROQ_MODEL,
        ),
        (
            "groq",
            "ollama_chat/qwen3:1.7b",
        ),
    ],
)
def test_provider_model_mismatch(
    provider,
    model,
):
    with pytest.raises(ValidationError):
        LLMConfig(
            provider=provider,
            model=model,
            api_key=FAKE_API_KEY,
        )


def test_groq_credentials_are_masked():
    config = LLMConfig(
        provider="groq",
        model=GROQ_MODEL,
        api_key=FAKE_API_KEY,
    )

    assert FAKE_API_KEY not in str(config)
    assert FAKE_API_KEY not in repr(config)
    assert FAKE_API_KEY not in config.model_dump_json()


def test_groq_environment_configuration(
    monkeypatch,
):
    monkeypatch.setenv(
        "LLM_PROVIDER",
        "groq",
    )

    monkeypatch.setenv(
        "GROQ_API_KEY",
        FAKE_API_KEY,
    )

    config = get_llm_config()

    assert config.provider == "groq"
    assert config.model == GROQ_MODEL
    assert config.max_tokens == 1024
    assert config.timeout == 60
    assert config.reasoning_effort == "low"
    assert config.api_base is None


def test_local_ignores_groq_credentials(
    monkeypatch,
):
    monkeypatch.setenv(
        "GROQ_API_KEY",
        FAKE_API_KEY,
    )

    config = get_llm_config()

    assert config.provider == "ollama"
    assert config.api_key is None


def test_groq_ignores_ollama_settings(
    monkeypatch,
):
    monkeypatch.setenv(
        "LLM_PROVIDER",
        "groq",
    )

    monkeypatch.setenv(
        "GROQ_API_KEY",
        FAKE_API_KEY,
    )

    monkeypatch.setenv(
        "LLM_API_BASE",
        "http://localhost:11434",
    )

    monkeypatch.setenv(
        "LLM_THINK",
        "true",
    )

    config = get_llm_config()

    assert config.api_base is None
    assert config.think is False


def test_groq_output_token_ceiling():
    import pytest
    from pydantic import ValidationError

    from agentguard.llm.config import LLMConfig

    with pytest.raises(
        ValidationError,
        match="Groq max_tokens cannot exceed 1024",
    ):
        LLMConfig(
            provider="groq",
            model="groq/openai/gpt-oss-20b",
            api_key="synthetic-test-key",
            max_tokens=1025,
        )


def test_groq_output_token_boundary():
    from agentguard.llm.config import LLMConfig

    config = LLMConfig(
        provider="groq",
        model="groq/openai/gpt-oss-20b",
        api_key="synthetic-test-key",
        max_tokens=1024,
    )

    assert config.max_tokens == 1024


def test_ollama_output_token_configuration_preserved():
    from agentguard.llm.config import LLMConfig

    config = LLMConfig(
        provider="ollama",
        model="ollama_chat/qwen3:1.7b",
        max_tokens=2048,
    )

    assert config.max_tokens == 2048
