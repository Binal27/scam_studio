"""Input entry point for Scam Studio.

Supported inputs: pasted text, .txt/.md/.csv, PDF, images, and audio.
This module only reads/extracts content; callers must sanitize before any
external model/API call.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from studio.extract import extract_from_file
from studio.sanitize import sanitize_text


TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".json"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
PDF_EXTENSIONS = {".pdf"}
AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}


def ingest_input(source: str | Path, *, source_type: str | None = None,
                 allow_remote_audio: bool = False) -> dict[str, Any]:
    """Ingest pasted text or a file and return sanitized text + metadata.

    `source` is interpreted as pasted text unless it points to an existing file.
    Audio transcription is local-first; remote Groq transcription is only used
    when explicitly enabled via allow_remote_audio=True.
    """
    candidate = Path(source) if isinstance(source, (str, Path)) else None
    is_file = bool(candidate and candidate.exists() and candidate.is_file())

    if is_file:
        path = candidate
        kind = source_type or _kind_from_extension(path.suffix.lower())
        extracted = extract_from_file(path, kind=kind,
                                      allow_remote_audio=allow_remote_audio)
        raw_text = extracted.get("text", "")
        metadata = {
            "source_type": kind,
            "source_name": path.name,
            "extraction_method": extracted.get("method", "unknown"),
            "warnings": extracted.get("warnings", []),
            "qr_detected": extracted.get("qr_detected", False),
        }
    else:
        kind = source_type or "text"
        raw_text = str(source)
        metadata = {
            "source_type": kind,
            "source_name": None,
            "extraction_method": "pasted_text",
            "warnings": [],
            "qr_detected": False,
        }

    safe = sanitize_text(raw_text)
    return {
        "text": safe["text"],
        "metadata": metadata,
        "redactions": safe["redactions"],
        "redaction_count": len(safe["redactions"]),
        "is_sanitized": True,
    }


def _kind_from_extension(extension: str) -> str:
    if extension in TEXT_EXTENSIONS:
        return "text_file"
    if extension in IMAGE_EXTENSIONS:
        return "image"
    if extension in PDF_EXTENSIONS:
        return "pdf"
    if extension in AUDIO_EXTENSIONS:
        return "audio"
    raise ValueError(f"Unsupported file type: {extension}")
