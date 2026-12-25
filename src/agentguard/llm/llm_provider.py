import time

from litellm import completion
from litellm.exceptions import (
    APIConnectionError,
    RateLimitError,
    Timeout,
)

from agentguard.llm.config import (
    LLMConfig,
    get_llm_config,
)
from agentguard.llm.exceptions import (
    LLMConnectionError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)


class LLMProvider:
    """Unified LiteLLM provider for Ollama and Groq."""

    def __init__(
        self,
        config: LLMConfig | None = None,
    ):
        self.config = config if config is not None else get_llm_config()

    def _build_completion_kwargs(
        self,
        prompt: str,
    ) -> dict:
        """Build common and provider-specific parameters."""

        kwargs = {
            "model": self.config.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "timeout": self.config.timeout,
            "stream": False,
            "num_retries": 0,
        }

        if self.config.provider == "ollama":
            kwargs.update(
                {
                    "api_base": self.config.api_base,
                    "think": self.config.think,
                }
            )

        elif self.config.provider == "groq":
            if self.config.api_key is None:
                raise LLMProviderError("Groq credentials are not configured")

            kwargs.update(
                {
                    "api_key": (self.config.api_key.get_secret_value()),
                    "reasoning_effort": (self.config.reasoning_effort),
                }
            )

        else:
            raise LLMProviderError("Unsupported LLM provider")

        return kwargs

    def generate(self, prompt: str) -> dict:
        """Generate a response using the configured provider."""

        if not isinstance(prompt, str):
            raise TypeError("Prompt must be a string")

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        start_time = time.perf_counter()

        try:
            kwargs = self._build_completion_kwargs(prompt)

            response = completion(**kwargs)

        except Timeout:
            raise LLMTimeoutError("LLM request timed out") from None

        except RateLimitError:
            raise LLMConnectionError("LLM provider rate limit exceeded") from None

        except APIConnectionError:
            raise LLMConnectionError("Unable to connect to LLM provider") from None

        except LLMProviderError:
            raise

        except Exception:
            raise LLMProviderError("LLM request failed") from None

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        try:
            choice = response.choices[0]
            content = choice.message.content

            if not isinstance(content, str):
                raise LLMResponseError("Invalid LLM response content")

            if not content.strip():
                raise LLMResponseError("Empty response received from LLM")

            usage = getattr(
                response,
                "usage",
                None,
            )

            return {
                "model": response.model,
                "response": content,
                "finish_reason": choice.finish_reason,
                "usage": {
                    "prompt_tokens": getattr(
                        usage,
                        "prompt_tokens",
                        None,
                    ),
                    "completion_tokens": getattr(
                        usage,
                        "completion_tokens",
                        None,
                    ),
                    "total_tokens": getattr(
                        usage,
                        "total_tokens",
                        None,
                    ),
                },
                "latency_ms": latency_ms,
            }

        except LLMResponseError:
            raise

        except Exception:
            raise LLMResponseError("Unable to process LLM response") from None
