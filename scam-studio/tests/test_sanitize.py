from studio.sanitize import sanitize_text, contains_sensitive_patterns


def test_redacts_common_indian_pii():
    raw = (
        "Name: Rahul Sharma. Phone: 9876543210. "
        "Aadhaar: 1234 5678 9012. UPI: rahul@oksbi. "
        "Email: rahul@example.com. Account: 123456789012."
    )
    result = sanitize_text(raw)
    safe = result["text"]
    for value in (
        "Rahul Sharma", "9876543210", "1234 5678 9012",
        "rahul@oksbi", "rahul@example.com", "123456789012"
    ):
        assert value not in safe
    assert not contains_sensitive_patterns(safe)


def test_defangs_urls():
    result = sanitize_text("Visit https://example.com/claim-now")
    assert "https://" not in result["text"]
    assert "[LINK REDACTED]" in result["text"]


def test_name_label_is_redacted():
    result = sanitize_text("Beneficiary: Priya Verma")
    assert "Priya Verma" not in result["text"]
    assert "PERSON_NAME" in result["text"]


def test_empty_input():
    result = sanitize_text("")
    assert result["text"] == ""
    assert result["redactions"] == []
