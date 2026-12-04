
"""Generate audience-specific, multilingual scam-awareness content."""
from __future__ import annotations

import os
import re

from dotenv import load_dotenv

load_dotenv()

from studio.prompts import ADAPT_SYSTEM_PROMPT, ADAPT_USER_PROMPT
from studio.schemas import ScamAnalysis, AdaptedContent


SUPPORTED_LANGUAGES = {"en", "hi", "ta", "bn", "mr"}

# Unicode ranges used to check that non-English scripts are present.
SCRIPT_PATTERNS = {
    "hi": re.compile(r"[\u0900-\u097F]"),  # Devanagari
    "mr": re.compile(r"[\u0900-\u097F]"),  # Devanagari
    "ta": re.compile(r"[\u0B80-\u0BFF]"),  # Tamil
    "bn": re.compile(r"[\u0980-\u09FF]"),  # Bengali
}


def _validate_localized_output(
    content: AdaptedContent,
    requested_language: str,
) -> None:
    """Check language code and presence of the expected writing system."""

    if content.language != requested_language:
        raise ValueError(
            f"Language mismatch: requested {requested_language}, "
            f"but Gemini returned {content.language}."
        )

    if requested_language == "en":
        return

    # Collect all user-facing text fields.
    text_parts = [
        content.reel_title,
        content.reel_hook,
        content.voiceover,
        content.poster_title,
        content.one_action,
        content.alt_text,
        *content.captions,
        *content.carousel_slides,
        *content.poster_points,
    ]

    combined_text = " ".join(text_parts)
    pattern = SCRIPT_PATTERNS[requested_language]

    if not pattern.search(combined_text):
        raise ValueError(
            f"Expected {requested_language} script was not found "
            "in the generated content. Check the Gemini response."
        )


def _english_fallback(
    analysis: ScamAnalysis,
    audience: str,
) -> AdaptedContent:
    """Deterministic English fallback when Gemini is unavailable."""

    help_slide = (
        "Report cyber fraud: call 1930 or use cybercrime.gov.in"
    )

    slides = [
        "Pause. Do not react to urgent messages.",
        "Check who contacted you.",
        "Never share OTP, PIN, or passwords.",
        "Do not open unknown links or QR codes.",
        "Verify through an official app or website.",
        help_slide,
    ]

    return AdaptedContent(
        language="en",
        audience=audience,
        reel_title="Pause Before You Pay",
        reel_hook=analysis.hook,
        voiceover=(
            f"EnfoldAI Scam Studio: {analysis.summary} "
            + " ".join(analysis.warning_signs[:3])
            + f" {analysis.safe_action} "
            "If money is lost to cyber fraud, call 1930."
        ),
        captions=[
            analysis.hook,
            *analysis.warning_signs[:3],
            analysis.safe_action,
        ][:8],
        carousel_slides=slides,
        poster_title="Pause. Check. Report.",
        poster_points=analysis.warning_signs[:3],
        one_action=analysis.safe_action,
        alt_text=(
            "EnfoldAI scam awareness graphic with a pause message, "
            "warning signs and reporting guidance."
        ),
    )


def adapt_content(
    analysis: ScamAnalysis,
    language: str = "en",
    audience: str = "student",
    *,
    use_llm: bool = True,
) -> AdaptedContent:
    """Generate content in the requested language and audience mode."""

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(
            f"Unsupported language: {language}. "
            f"Choose one of {sorted(SUPPORTED_LANGUAGES)}."
        )

    if audience not in {"elderly", "student", "shopkeeper"}:
        raise ValueError("Unsupported audience mode.")

    api_key = os.getenv("GEMINI_API_KEY")

    # Non-English output must never silently fall back to English.
    if not use_llm or not api_key:
        if language != "en":
            raise RuntimeError(
                f"Cannot generate {language} content without Gemini. "
                "Enable Gemini by configuring GEMINI_API_KEY."
            )

        return _english_fallback(analysis, audience)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)

        prompt = (
            ADAPT_SYSTEM_PROMPT
            + "\n"
            + ADAPT_USER_PROMPT.format(
                analysis_json=analysis.model_dump_json(),
                language=language,
                audience=audience,
            )
        )

        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = AdaptedContent.model_validate_json(response.text)

        _validate_localized_output(result, language)

        return result

    except Exception as exc:
        if language != "en":
            raise RuntimeError(
                f"Could not generate valid {language} content. "
                f"Original error: {exc}"
            ) from exc

        # English can use the deterministic local fallback.
        return _english_fallback(analysis, audience)

