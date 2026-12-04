from pathlib import Path

from studio.ingest import ingest_input


def test_pasted_text_is_sanitized():
    result = ingest_input("Urgent! Call 9876543210 or email help@example.com")
    assert result["is_sanitized"] is True
    assert "9876543210" not in result["text"]
    assert "help@example.com" not in result["text"]
    assert result["redaction_count"] >= 2


def test_text_file_ingestion(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("Your account number is 123456789012", encoding="utf-8")
    result = ingest_input(sample)
    assert result["metadata"]["source_type"] == "text_file"
    assert "123456789012" not in result["text"]
