import time

from litellm import completion
from litellm.exceptions import (
    APIConnectionError,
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
    def __init__(
        self,
        config: LLMConfig | None = None,
    ):
        self.config = config or get_llm_config()

    def generate(self, prompt: str) -> dict:

        if not isinstance(prompt, str):
            raise TypeError("Prompt must be a string")

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        start_time = time.perf_counter()

        try:
            response = completion(
                model=self.config.model,
                api_base=self.config.api_base,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                timeout=self.config.timeout,
                stream=False,
                num_retries=0,
                think=self.config.think,
            )

        except Timeout:
            raise LLMTimeoutError("LLM request timed out") from None

        except APIConnectionError:
            raise LLMConnectionError("Unable to connect to LLM provider") from None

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

            usage = getattr(response, "usage", None)

            return {
                "model": response.model,
                "response": content,
                "finish_reason": choice.finish_reason,
                "usage": {
                    "prompt_tokens": getattr(usage, "prompt_tokens", None),
                    "completion_tokens": getattr(usage, "completion_tokens", None),
                    "total_tokens": getattr(usage, "total_tokens", None),
                },
                "latency_ms": latency_ms,
            }

        except LLMResponseError:
            raise

        except Exception:
            raise LLMResponseError("Unable to process LLM response") from None
