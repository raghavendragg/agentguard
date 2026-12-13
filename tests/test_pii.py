import pytest

from agentguard.security.pii_detector import detect_sensitive_data


def test_email_detection():

    result = detect_sensitive_data("Contact me at user@gmail.com")

    assert result["contains_sensitive_data"] is True
    assert result["entity_counts"]["EMAIL"] == 1
    assert "[EMAIL]" in result["masked_text"]


def test_phone_detection():

    result = detect_sensitive_data("My phone number is 9876543210")

    assert result["entity_counts"]["PHONE"] == 1
    assert "[PHONE]" in result["masked_text"]


def test_pan_detection():

    result = detect_sensitive_data("My PAN is ABCDE1234F")

    assert result["entity_counts"]["PAN"] == 1
    assert "[PAN]" in result["masked_text"]


def test_secret_detection():

    result = detect_sensitive_data("My API key is sk-" + "a" * 25)

    assert result["entity_counts"]["OPENAI_STYLE_KEY"] == 1
    assert "[OPENAI_STYLE_KEY]" in result["masked_text"]


def test_normal_text():

    result = detect_sensitive_data("Explain artificial intelligence")

    assert result["contains_sensitive_data"] is False
    assert result["total_entities"] == 0


def test_multiple_entities():

    result = detect_sensitive_data("Email: user@gmail.com, Phone: 9876543210")

    assert result["total_entities"] == 2
    assert "[EMAIL]" in result["masked_text"]
    assert "[PHONE]" in result["masked_text"]


def test_invalid_input():

    with pytest.raises(TypeError):
        detect_sensitive_data(None)
