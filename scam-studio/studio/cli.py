from __future__ import annotations
import argparse
from pathlib import Path
from studio.ingest import ingest_input
from studio.analyze import analyze_scam
from studio.adapt import adapt_content
from studio.guard import validate_content, repair_once
from studio.render import render_carousel, render_poster, write_alt_text
from studio.reel import create_reel
from studio.package import create_summary, package_outputs


def main():
    parser = argparse.ArgumentParser(description="EnfoldAI Scam Studio")
    parser.add_argument("input", help="Text or path to a file")
    parser.add_argument("--language", default="en", choices=["en", "hi", "ta", "bn", "mr"])
    parser.add_argument("--audience", default="student", choices=["elderly", "student", "shopkeeper"])
    parser.add_argument("--no-llm", action="store_true", help="Use deterministic local fallback")
    parser.add_argument("--skip-reel", action="store_true")
    args = parser.parse_args()

    ingested = ingest_input(args.input)
    if not ingested["text"].strip():
        raise SystemExit("No text extracted. Check OCR/audio setup or try pasted text.")
    analysis = analyze_scam(ingested["text"], use_llm=not args.no_llm)
    adapted = adapt_content(analysis, args.language, args.audience, use_llm=not args.no_llm)
    ok, errors = validate_content(adapted)
    if not ok:
        adapted = repair_once(adapted)
        ok, errors = validate_content(adapted)
    if not ok:
        raise SystemExit("Safety guard blocked output: " + "; ".join(errors))

    carousel = render_carousel(adapted)
    poster = render_poster(adapted)
    alt = write_alt_text(adapted)
    summary = create_summary(analysis, adapted)
    reel = None if args.skip_reel else create_reel(adapted)
    bundle = package_outputs()
    print("Analysis:", analysis.model_dump_json(indent=2))
    print("Carousel:", carousel)
    print("Poster:", poster)
    print("Alt text:", alt)
    print("Summary:", summary)
    print("Reel:", reel)
    print("Bundle:", bundle)


if __name__ == "__main__":
    main()
