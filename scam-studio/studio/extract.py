
import subprocess
from pathlib import Path

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_from_image(image_path: str) -> str:
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    result = subprocess.run(
        [TESSERACT_PATH, str(image_path), "stdout", "-l", "eng"],
        capture_output=True,
        text=True,
        check=True
    )

    return result.stdout.strip()


def extract_from_file(
    file_path: str,
    kind: str | None = None,
    allow_remote_audio: bool = False
) -> str:

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.suffix.lower()

    # Image OCR
    if extension in [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"]:
        return {"text": extract_from_image(str(file_path))}

    # Text files
    if extension in [".txt", ".md", ".csv"]:
       return {"text": file_path.read_text(encoding="utf-8", errors="replace")}

    # PDF extraction
    if extension == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(file_path))
        return {
    "text": "\n".join(
        page.extract_text() or "" for page in reader.pages
    )
}
    raise ValueError(f"Unsupported file type: {extension}")
