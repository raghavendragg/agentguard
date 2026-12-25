import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    model_validator,
)

load_dotenv()
GROQ_MAX_OUTPUT_TOKENS = 1024


class LLMConfig(BaseModel):
    """Configuration for local and cloud LLM providers."""

    model_config = ConfigDict(
        hide_input_in_errors=True,
    )

    provider: Literal["ollama", "groq"] = "ollama"

    model: str = Field(
        default="ollama_chat/qwen3:1.7b",
        min_length=1,
    )

    api_base: str | None = "http://localhost:11434"

    api_key: SecretStr | None = None

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2,
    )

    max_tokens: int = Field(
        default=256,
        gt=0,
    )

    timeout: float = Field(
        default=120,
        gt=0,
    )

    think: bool = False

    reasoning_effort: Literal[
        "low",
        "medium",
        "high",
    ] = "low"

    @model_validator(mode="after")
    def validate_provider_configuration(self):
        """Validate provider-specific settings."""

        if self.provider == "ollama":
            if not self.model.startswith("ollama_chat/"):
                raise ValueError("Ollama requires an ollama_chat model")

            if not self.api_base or not self.api_base.strip():
                raise ValueError("Ollama API base is required")

            # Never retain Groq credentials in Ollama mode.
            self.api_key = None

        elif self.provider == "groq":
            if self.model != "groq/openai/gpt-oss-20b":
                raise ValueError("Unsupported Groq model")

            if self.api_key is None or not self.api_key.get_secret_value().strip():
                raise ValueError("GROQ_API_KEY is required")

            if self.max_tokens > GROQ_MAX_OUTPUT_TOKENS:
                raise ValueError(
                    f"Groq max_tokens cannot exceed {GROQ_MAX_OUTPUT_TOKENS}"
                )

            # Ignore Ollama-specific configuration.
            self.api_base = None
            self.think = False

        return self


def get_llm_config() -> LLMConfig:
    """Load provider-specific environment configuration."""

    provider = os.getenv(
        "LLM_PROVIDER",
        "ollama",
    )

    is_groq = provider == "groq"

    default_model = "groq/openai/gpt-oss-20b" if is_groq else "ollama_chat/qwen3:1.7b"

    return LLMConfig(
        provider=provider,
        model=os.getenv(
            "LLM_MODEL",
            default_model,
        ),
        api_base=(
            None
            if is_groq
            else os.getenv(
                "LLM_API_BASE",
                "http://localhost:11434",
            )
        ),
        api_key=(os.getenv("GROQ_API_KEY") or None if is_groq else None),
        temperature=os.getenv(
            "LLM_TEMPERATURE",
            "0.2",
        ),
        max_tokens=os.getenv(
            "LLM_MAX_TOKENS",
            "1024" if is_groq else "256",
        ),
        timeout=os.getenv(
            "LLM_TIMEOUT",
            "60" if is_groq else "120",
        ),
        think=(False if is_groq else os.getenv("LLM_THINK", "false")),
        reasoning_effort=(
            os.getenv(
                "LLM_REASONING_EFFORT",
                "low",
            )
            if is_groq
            else "low"
        ),
    )
