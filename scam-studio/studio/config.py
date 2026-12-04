import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FONT_DIR = BASE_DIR / "fonts"
TEMPLATE_DIR = BASE_DIR / "studio" / "templates"
DATA_DIR = BASE_DIR / "studio" / "data"

OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "outputs")
SAMPLE_DIR = BASE_DIR / os.getenv("SAMPLE_DIR", "samples")

APP_NAME = os.getenv("APP_NAME", "EnfoldAI Scam Studio")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

VIDEO_WIDTH = int(os.getenv("VIDEO_WIDTH", "720"))
VIDEO_HEIGHT = int(os.getenv("VIDEO_HEIGHT", "1280"))
VIDEO_CRF = int(os.getenv("VIDEO_CRF", "28"))

ENABLE_PII_REDACTION = os.getenv("ENABLE_PII_REDACTION", "true").lower() == "true"
ENABLE_QR_DETECTION = os.getenv("ENABLE_QR_DETECTION", "true").lower() == "true"

OFFICIAL_ADVICE = {
    "cyber_fraud_helpline": "1930",
    "cybercrime_portal": "cybercrime.gov.in",
    "chakshu_portal": "sancharsaathi.gov.in",
}

LANGUAGES = {
    "en": {
        "name": "English",
        "font_regular": "NotoSans-Regular.ttf",
        "font_bold": "NotoSans-Bold.ttf",
        "tts_voice": "en-IN-NeerjaNeural",
        "locale": "en-IN",
    },
    "hi": {
        "name": "Hindi",
        "font_regular": "NotoSansDevanagari-Regular.ttf",
        "font_bold": "NotoSansDevanagari-Bold.ttf",
        "tts_voice": "hi-IN-SwaraNeural",
        "locale": "hi-IN",
    },
    "ta": {
        "name": "Tamil",
        "font_regular": "NotoSansTamil-Regular.ttf",
        "font_bold": "NotoSansTamil-Bold.ttf",
        "tts_voice": "ta-IN-PallaviNeural",
        "locale": "ta-IN",
    },
    "bn": {
        "name": "Bengali",
        "font_regular": "NotoSansBengali-Regular.ttf",
        "font_bold": "NotoSansBengali-Bold.ttf",
        "tts_voice": "bn-IN-TanishaaNeural",
        "locale": "bn-IN",
    },
    "mr": {
        "name": "Marathi",
        "font_regular": "NotoSansDevanagari-Regular.ttf",
        "font_bold": "NotoSansDevanagari-Bold.ttf",
        "tts_voice": "mr-IN-AarohiNeural",
        "locale": "mr-IN",
    },
}

DEFAULT_LANGUAGE = "en"

AUDIENCES = {
    "elderly": {
        "name": "Elderly",
        "tone": "Simple, calm, reassuring",
        "sentence_style": "Very short sentences",
    },
    "student": {
        "name": "Student",
        "tone": "Friendly, direct, relatable",
        "sentence_style": "Short conversational sentences",
    },
    "shopkeeper": {
        "name": "Shopkeeper",
        "tone": "Practical, clear, business-oriented",
        "sentence_style": "Short actionable sentences",
    },
}

DEFAULT_AUDIENCE = "student"
OUTPUT_FORMATS = ["reel", "carousel", "poster"]

ALLOWED_ICONS = {
    "alert-triangle", "shield-check", "phone", "smartphone", "wallet",
    "credit-card", "lock", "eye", "message-circle", "badge-alert",
    "file-warning", "check-circle", "headphones", "landmark", "users",
    "hand", "clock", "qr-code",
}

