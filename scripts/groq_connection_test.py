import os
from time import perf_counter

import httpx
from litellm import completion

GROQ_API_BASE = "https://api.groq.com/openai/v1"

GROQ_MODEL = "openai/gpt-oss-20b"

LITELLM_MODEL = f"groq/{GROQ_MODEL}"


def get_api_key() -> str:
    """Load Groq credentials without exposing them."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")

    return api_key


def verify_groq_connection(api_key: str) -> None:
    """Verify authentication and model availability."""

    print("\nSTEP 1: Groq API connectivity")
    print("-" * 50)

    try:
        with httpx.Client(
            base_url=GROQ_API_BASE,
            headers={
                "Authorization": f"Bearer {api_key}",
            },
            timeout=30.0,
        ) as client:
            response = client.get("models")

            print("HTTP status:", response.status_code)

            if response.status_code != 200:
                raise RuntimeError(f"Groq API returned HTTP {response.status_code}")

            payload = response.json()

            available_models = {model["id"] for model in payload.get("data", [])}

            print(
                "Available models:",
                len(available_models),
            )

            if GROQ_MODEL not in available_models:
                raise RuntimeError("Selected model is not available")

            print("Selected model:", GROQ_MODEL)
            print("GROQ API CONNECTIVITY: PASSED")

    except httpx.RequestError as exc:
        raise RuntimeError(f"Groq connection failed: {type(exc).__name__}") from None


def verify_litellm_completion(api_key: str) -> None:
    """Verify Groq inference using LiteLLM."""

    print("\nSTEP 2: LiteLLM completion")
    print("-" * 50)

    start_time = perf_counter()

    try:
        response = completion(
            model=LITELLM_MODEL,
            api_key=api_key,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Explain artificial intelligence in two short sentences."
                    ),
                }
            ],
            temperature=0.2,
            max_tokens=1024,
            reasoning_effort="low",
            timeout=60,
            num_retries=0,
            stream=False,
        )

    except Exception as exc:
        raise RuntimeError(f"LiteLLM completion failed: {type(exc).__name__}") from None

    latency = perf_counter() - start_time

    choice = response.choices[0]

    content = choice.message.content

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("Groq returned an empty response")

    usage = response.usage

    if usage is None:
        raise RuntimeError("Token usage metadata is missing")

    assert usage.prompt_tokens > 0
    assert usage.completion_tokens > 0
    assert usage.total_tokens > 0

    print("Requested model:", LITELLM_MODEL)
    print("Returned model:", response.model)
    print("Finish reason:", choice.finish_reason)

    print("\nLLM response:")
    print(content)

    print("\nToken usage:")
    print("Input tokens:", usage.prompt_tokens)
    print("Output tokens:", usage.completion_tokens)
    print("Total tokens:", usage.total_tokens)

    print(f"Latency: {latency:.2f} seconds")

    print("\nLITELLM COMPLETION: PASSED")


def main() -> None:
    """Execute independent Groq smoke tests."""

    print("=" * 50)
    print("AGENTGAURD GROQ CONNECTION TEST")
    print("=" * 50)

    api_key = get_api_key()

    print("API key configured: True")

    verify_groq_connection(api_key)

    verify_litellm_completion(api_key)

    print("\n" + "=" * 50)
    print("GROQ CONNECTION TEST: PASSED")
    print("=" * 50)


if __name__ == "__main__":
    main()
