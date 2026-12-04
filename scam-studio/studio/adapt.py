from __future__ import annotations
import json
import os
from dotenv import load_dotenv
load_dotenv()
from studio.prompts import ADAPT_SYSTEM_PROMPT, ADAPT_USER_PROMPT
from studio.schemas import ScamAnalysis, AdaptedContent


def adapt_content(analysis: ScamAnalysis, language: str = "en",
                  audience: str = "student", *, use_llm: bool = True) -> AdaptedContent:
    if language not in {"en", "hi", "ta", "bn", "mr"}:
        raise ValueError("Unsupported language")
    if audience not in {"elderly", "student", "shopkeeper"}:
        raise ValueError("Unsupported audience mode")

    if use_llm and os.getenv("GEMINI_API_KEY"):
        try:
            from google import genai
            client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
            prompt = ADAPT_SYSTEM_PROMPT + "\n" + ADAPT_USER_PROMPT.format(
                analysis_json=analysis.model_dump_json(),
                language=language,
                audience=audience,
            )
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            return AdaptedContent.model_validate_json(response.text)
        except Exception:
            pass

    help_slide = "Report cyber fraud: call 1930 or use cybercrime.gov.in"
    slides = [
        "Pause. Do not react to urgent messages.",
        "Check who contacted you.",
        "Never share OTP, PIN, or passwords.",
        "Do not open unknown links or QR codes.",
        "Verify through an official app or website.",
        help_slide,
    ]
    return AdaptedContent(
        language=language,
        audience=audience,
        reel_title="Pause Before You Pay",
        reel_hook=analysis.hook,
        voiceover=(
            f"EnfoldAI Scam Studio: {analysis.summary} "
            + " ".join(analysis.warning_signs[:3])
            + f" {analysis.safe_action} If money is lost to cyber fraud, call 1930."
        ),
        captions=[analysis.hook] + analysis.warning_signs[:3] + [analysis.safe_action],
        carousel_slides=slides,
        poster_title="Pause. Check. Report.",
        poster_points=analysis.warning_signs[:3],
        one_action=analysis.safe_action,
        alt_text="EnfoldAI scam awareness graphic with a pause message, warning signs and reporting guidance.",
    )
