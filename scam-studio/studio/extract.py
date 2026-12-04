"""Text extraction adapters for documents, screenshots, and audio."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def extract_from_file(path: str | Path, *, kind: str | None = None,
                      allow_remote_audio: bool = False) -> dict[str, Any]:
    file_path = Path(path)
    kind = kind or _kind_from_extension(file_path.suffix.lower())

    if kind in {"text_file", "text"}:
        return {"text": file_path.read_text(encoding="utf-8", errors="replace"),
                "method": "utf8"}
    if kind == "pdf":
        return extract_pdf(file_path)
    if kind == "image":
        return extract_image(file_path)
    if kind == "audio":
        return transcribe_audio(file_path, allow_remote_audio=allow_remote_audio)
    raise ValueError(f"Unsupported input kind: {kind}")


def extract_pdf(path: str | Path) -> dict[str, Any]:
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise RuntimeError("PDF support requires PyMuPDF. Install with: pip install pymupdf") from exc

    chunks: list[str] = []
    with fitz.open(str(path)) as document:
        for page_number, page in enumerate(document, start=1):
            page_text = page.get_text("text").strip()
            if page_text:
                chunks.append(f"[Page {page_number}]\n{page_text}")
    return {"text": "\n\n".join(chunks), "method": "pymupdf",
            "warnings": [] if chunks else ["No selectable text found; scanned PDFs need OCR."]}


def extract_image(path: str | Path) -> dict[str, Any]:
    """OCR image text and detect QR regions; QR contents are never decoded."""
    try:
        import cv2
        import numpy as np
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError(
            "Image OCR requires Pillow, opencv-python-headless, and pytesseract."
        ) from exc

    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Could not open image: {path}")

    qr_detected = False
    detector = cv2.QRCodeDetector()
    try:
        decoded, points, _ = detector.detectAndDecode(image)
        if points is not None:
            qr_detected = True
            pts = points.astype("int32").reshape(-1, 2)
            x, y = pts.min(axis=0)
            x2, y2 = pts.max(axis=0)
            # Blur the QR region in memory. We deliberately do not decode/store it.
            roi = image[max(0, y):max(0, y2), max(0, x):max(0, x2)]
            if roi.size:
                image[max(0, y):max(0, y2), max(0, x):max(0, x2)] = cv2.GaussianBlur(
                    roi, (31, 31), 0
                )
    except Exception:
        # QR detection is best-effort; OCR can still continue.
        pass

    pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    text = pytesseract.image_to_string(pil_image)
    warnings = []
    if qr_detected:
        warnings.append("QR code detected; its region was blurred in memory and its payload was not decoded.")
    if not text.strip():
        warnings.append("OCR returned no text. Check that Tesseract is installed and on PATH.")
    return {"text": text, "method": "tesseract_ocr",
            "warnings": warnings, "qr_detected": qr_detected}


def transcribe_audio(path: str | Path, *, allow_remote_audio: bool = False) -> dict[str, Any]:
    """Transcribe audio with local faster-whisper, or optional Groq fallback.

    Remote transcription is disabled by default because the audio may contain
    personal information. Enable it only after obtaining the user's consent.
    """
    audio_path = Path(path)
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(audio_path))
        text = " ".join(segment.text.strip() for segment in segments).strip()
        return {"text": text, "method": "faster_whisper_local", "warnings": []}
    except ImportError:
        pass

    if not allow_remote_audio:
        return {
            "text": "",
            "method": "audio_transcription_unavailable",
            "warnings": [
                "Install faster-whisper for local transcription. Remote Groq transcription "
                "was not used because allow_remote_audio=False."
            ],
        }

    try:
        import os
        from groq import Groq
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        with audio_path.open("rb") as audio_file:
            result = client.audio.transcriptions.create(
                file=(audio_path.name, audio_file.read()),
                model="whisper-large-v3-turbo",
                response_format="text",
            )
        return {"text": str(result), "method": "groq_whisper_remote",
                "warnings": ["Audio was sent to the configured Groq transcription service."]}
    except Exception as exc:
        return {"text": "", "method": "audio_transcription_failed",
                "warnings": [f"Audio transcription failed: {type(exc).__name__}: {exc}"]}


def _kind_from_extension(extension: str) -> str:
    if extension in {".txt", ".md", ".csv", ".json"}:
        return "text_file"
    if extension in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}:
        return "image"
    if extension == ".pdf":
        return "pdf"
    if extension in {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}:
        return "audio"
    raise ValueError(f"Unsupported file type: {extension}")
