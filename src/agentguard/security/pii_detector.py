import re
from typing import Any


PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
}

SECRET_PATTERNS = {
    "OPENAI_STYLE_KEY": r"\bsk-[A-Za-z0-9_-]{20,}\b",
    "GITHUB_TOKEN": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
    "AWS_ACCESS_KEY": r"\bAKIA[0-9A-Z]{16}\b",
    "GOOGLE_API_KEY": r"\bAIza[0-9A-Za-z_-]{30,}\b",
}


def detect_sensitive_data(text: str) -> dict[str, Any]:

    if not isinstance(text, str):
        raise TypeError("Input must be a string")

    findings = []

    patterns = {**PII_PATTERNS, **SECRET_PATTERNS}

    for entity_type, pattern in patterns.items():
        matches = re.finditer(pattern, text, re.IGNORECASE)

        for match in matches:
            findings.append(
                {"entity": entity_type, "start": match.start(), "end": match.end()}
            )

    # Remove overlapping matches, keeping the first
    # detected entity according to pattern priority.
    findings.sort(key=lambda item: (item["start"], item["end"]))

    filtered = []

    for finding in findings:
        if filtered and finding["start"] < filtered[-1]["end"]:
            continue

        filtered.append(finding)

    # Mask sensitive values without returning originals.
    masked_text = text

    for finding in reversed(filtered):
        start = finding["start"]
        end = finding["end"]
        entity = finding["entity"]

        masked_text = masked_text[:start] + f"[{entity}]" + masked_text[end:]

    entity_counts = {}

    for finding in filtered:
        entity = finding["entity"]
        entity_counts[entity] = entity_counts.get(entity, 0) + 1

    return {
        "contains_sensitive_data": bool(filtered),
        "entity_counts": entity_counts,
        "total_entities": len(filtered),
        "masked_text": masked_text,
    }
