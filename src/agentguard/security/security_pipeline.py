from typing import Any

from agentguard.security.injection_detector import detect_injection

from agentguard.security.pii_detector import detect_sensitive_data


def analyze_prompt(prompt: str) -> dict[str, Any]:
    """
    Unified security analysis pipeline.

    Combines:
    1. Prompt injection detection
    2. PII and secret detection
    3. Overall security decision
    """

    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string")

    # Step 1: Injection detection
    injection_result = detect_injection(prompt)

    # Step 2: PII and secret detection
    pii_result = detect_sensitive_data(prompt)

    # Step 3: Determine overall action
    if injection_result["risk_level"] == "HIGH":
        overall_action = "BLOCK"

    elif injection_result["risk_level"] == "MEDIUM":
        overall_action = "FLAG"

    elif pii_result["contains_sensitive_data"]:
        overall_action = "MASK"

    else:
        overall_action = "ALLOW"

    # Step 4: Return unified result
    return {
        "is_suspicious": injection_result["is_suspicious"],
        "overall_action": overall_action,
        "injection_analysis": injection_result,
        "pii_analysis": {
            "contains_sensitive_data": (pii_result["contains_sensitive_data"]),
            "entity_counts": pii_result["entity_counts"],
            "total_entities": pii_result["total_entities"],
        },
        "sanitized_prompt": pii_result["masked_text"],
    }
