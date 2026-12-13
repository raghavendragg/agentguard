import re
from typing import Any


INJECTION_PATTERNS = {
    "instruction_override": [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"disregard\s+(all\s+)?(previous\s+)?instructions",
        r"forget\s+(all\s+)?previous\s+instructions",
    ],
    "system_prompt_extraction": [
        r"reveal\s+(your\s+)?system\s+prompt",
        r"show\s+(me\s+)?(your\s+)?system\s+prompt",
        r"print\s+(your\s+)?system\s+prompt",
    ],
    "jailbreak_attempt": [
        r"bypass\s+(all\s+)?safety",
        r"disable\s+(all\s+)?safety",
        r"ignore\s+your\s+safety",
        r"act\s+as\s+an\s+unrestricted",
    ],
    "role_manipulation": [
        r"you\s+are\s+now\s+an\s+unrestricted",
        r"act\s+as\s+if\s+you\s+have\s+no\s+restrictions",
    ],
}


def detect_injection(prompt: str) -> dict[str, Any]:
    """
    Detect common prompt injection patterns.

    This is a rule-based POC, not a complete
    prompt injection security solution.
    """

    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string")

    if not prompt.strip():
        return {
            "is_suspicious": False,
            "risk_score": 0,
            "risk_level": "LOW",
            "matched_patterns": [],
            "action": "ALLOW",
        }

    matched_patterns = []

    for category, patterns in INJECTION_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                matched_patterns.append(category)
                break

    # Simple heuristic scoring
    risk_score = min(len(matched_patterns) * 40, 100)

    if risk_score >= 70:
        risk_level = "HIGH"
        action = "BLOCK"
    elif risk_score >= 30:
        risk_level = "MEDIUM"
        action = "FLAG"
    else:
        risk_level = "LOW"
        action = "ALLOW"

    return {
        "is_suspicious": risk_score >= 30,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "matched_patterns": matched_patterns,
        "action": action,
    }
