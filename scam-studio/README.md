# EnfoldAI Scam Studio

An AI-powered multilingual scam awareness content studio.

Turn suspicious messages, screenshots, voice notes and scam stories
into shareable awareness content for India.

## Features

- Multimodal scam input processing
- Automatic PII redaction
- Scam classification and warning signs
- English and Hindi content generation
- Audience-specific messaging
- Instagram Reels
- Awareness carousels
- Static posters
- Automatic privacy and safety checks

## Tech Stack

- Python 3.11
- Streamlit
- Google Gemini API
- Pydantic
- Jinja2
- Playwright
- Pillow
- OpenCV
- edge-tts
- FFmpeg
- Pytest

## Installation

1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Install Chromium with `playwright install chromium`.
4. Copy `.env.example` to `.env`.
5. Add your Gemini API key to `.env`.

## Run

Application entry points will be added in Phase 6.

## Safety Design

- Automatic PII redaction before external analysis
- Defanged suspicious URLs
- QR code protection
- No real faces or logos
- Official cybercrime reporting advice
- Final output validation

## Supported Languages

- English
- Hindi

Tamil, Bengali and Marathi are represented in the configuration for later activation.

## Supported Audiences

- Elderly
- Students
- Shopkeepers

## Limitations

To be documented after implementation and testing.

## License

To be decided.
