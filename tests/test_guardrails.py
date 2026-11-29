from support_agent.guardrails import redact


def test_valid_card_redacted():
    assert "[REDACTED_CARD]" in redact("my card is 4111 1111 1111 1111 thanks")


def test_non_card_number_kept():
    assert redact("order 1234567890123") == "order 1234567890123"


def test_ssn_redacted():
    assert redact("ssn 123-45-6789") == "ssn [REDACTED_SSN]"
