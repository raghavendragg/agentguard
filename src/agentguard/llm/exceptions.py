class LLMProviderError(Exception):
    """Base exception for LLM provider failures."""


class LLMConnectionError(LLMProviderError):
    """Raised when the LLM provider is unavailable."""


class LLMTimeoutError(LLMProviderError):
    """Raised when an LLM request times out."""


class LLMResponseError(LLMProviderError):
    """Raised when the LLM returns an invalid response."""
