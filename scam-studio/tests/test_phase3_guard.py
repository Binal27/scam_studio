from studio.analyze import analyze_scam
from studio.adapt import adapt_content
from studio.guard import validate_content
from studio.ingest import ingest_input


def test_deterministic_pipeline_and_guard():
    safe = ingest_input("Your KYC is expired. Update immediately using this link.")
    analysis = analyze_scam(safe["text"], use_llm=False)
    adapted = adapt_content(analysis, "en", "student", use_llm=False)
    valid, errors = validate_content(adapted)
    assert valid, errors
    assert len(adapted.carousel_slides) >= 5
    assert all(len(x.split()) <= 12 for x in adapted.carousel_slides)
