# Phase 2 testing

From the project root, with `.venv` activated:

```powershell
python -m pip install pytest pymupdf pillow opencv-python-headless pytesseract
python -m pytest -q
```

For screenshot OCR, install the Tesseract application separately and ensure
`tesseract.exe` is on PATH. Python's `pytesseract` package is only a wrapper.

For local audio transcription, optionally install `faster-whisper`. Remote
Groq transcription is disabled unless the caller explicitly passes
`allow_remote_audio=True`; audio may contain personal information.
