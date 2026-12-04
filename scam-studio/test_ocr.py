
import subprocess

def extract_image_text(image_path):
    result = subprocess.run(
        [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            image_path,
            "stdout"
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return result.stdout.strip()


image_path = r"C:\Users\user\Downloads\WhatsApp Image 2026-11-17 at 23.57.40.jpeg"

try:
    text = extract_image_text(image_path)
    print("Extracted text:")
    print(text)
except Exception as e:
    print("OCR error:", e)
