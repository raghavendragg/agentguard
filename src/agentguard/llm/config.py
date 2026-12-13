import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field


load_dotenv()


class LLMConfig(BaseModel):
    model: str = "ollama_chat/qwen3:1.7b"
    api_base: str = "http://localhost:11434"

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


def get_llm_config() -> LLMConfig:
    return LLMConfig(
        model=os.getenv(
            "LLM_MODEL",
            "ollama_chat/qwen3:1.7b",
        ),
        api_base=os.getenv(
            "LLM_API_BASE",
            "http://localhost:11434",
        ),
        temperature=os.getenv("LLM_TEMPERATURE", "0.2"),
        max_tokens=os.getenv("LLM_MAX_TOKENS", "256"),
        timeout=os.getenv("LLM_TIMEOUT", "120"),
        think=os.getenv("LLM_THINK", "false"),
    )
