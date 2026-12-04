
from __future__ import annotations

import json
import os
from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from typing import Any

from studio.prompts import ANALYZE_SYSTEM_PROMPT, ANALYZE_USER_PROMPT
from studio.schemas import ScamAnalysis
from studio.sanitize import contains_sensitive_patterns

KB_PATH = Path(__file__).parent / "data" / "scam_kb.json"


def load_knowledge_base() -> dict[str, Any]:
    return json.loads(KB_PATH.read_text(encoding="utf-8"))


def match_knowledge(
    text: str,
    kb: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    kb = kb or load_knowledge_base()
    lower = text.lower()
    matches = []

    for item in kb.get("scams", []):
        hits = [s for s in item["signals"] if s.lower() in lower]

        if hits:
            matches.append({
                "name": item["name"],
                "signals": hits[:4],
                "warning_signs": item["warning_signs"],
                "safe_action": item["safe_action"],
            })

    return matches[:4]


def analyze_scam(
    sanitized_text: str,
    *,
    use_llm: bool = True
) -> ScamAnalysis:

    if not sanitized_text.strip():
        raise ValueError("No readable text was extracted from the input.")

    # PRIVACY CHECK: Block detectable sensitive information before AI calls.
    if contains_sensitive_patterns(sanitized_text):
        raise ValueError(
            "Privacy check failed: unsanitized sensitive information detected."
        )

    kb = load_knowledge_base()
    matches = match_knowledge(sanitized_text, kb)

    if use_llm and os.getenv("GEMINI_API_KEY"):
        try:
            from google import genai

            client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

            prompt = ANALYZE_SYSTEM_PROMPT + "\n" + ANALYZE_USER_PROMPT.format(
                sanitized_text=sanitized_text[:8000],
                knowledge_context=json.dumps(matches, ensure_ascii=False),
            )

            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )

            return ScamAnalysis.model_validate_json(response.text)

        except Exception:
            # Safe deterministic fallback; never pretend an LLM call succeeded.
            pass

    if matches:
        chosen = matches[0]

        return ScamAnalysis(
            scam_type=chosen["name"],
            summary=f"The message contains signals commonly associated with {chosen['name'].lower()}.",
            hook="Pause before you respond. Could this message be a scam?",
            warning_signs=chosen["warning_signs"][:4],
            target_audience=["general public"],
            safe_action=chosen["safe_action"],
            confidence=0.72,
            evidence_phrases=chosen["signals"],
        )

    return ScamAnalysis(
        scam_type="Potential suspicious message",
        summary="The content could not be confidently matched to a known scam pattern.",
        hook="Not sure about a message? Pause and verify first.",
        warning_signs=[
            "Unexpected message asks for money or sensitive information",
            "The sender pressures you to act immediately",
        ],
        target_audience=["general public"],
        safe_action="Do not click links or share sensitive information. Verify independently using an official channel.",
        confidence=0.35,
        evidence_phrases=[],
    )

