# EnfoldAI Scam Studio

**Turning scam messages into actionable public awareness content.**

EnfoldAI Scam Studio is an AI-powered scam-awareness content generation platform that transforms suspicious messages, WhatsApp screenshots, voice recordings, and other potentially fraudulent content into easy-to-understand awareness material.

It helps people recognize common scam patterns, understand warning signs, and take the right steps to protect themselves.

## Key Features

### 1. Multi-format Input
Users can submit suspicious content through:
- Pasted SMS, WhatsApp messages, or text.
- Text files (`.txt`, `.md`, `.csv`, `.json`).
- Images and screenshots.
- PDF documents.
- Audio recordings and voice notes.

### 2. AI-powered Scam Analysis
The platform analyzes submitted content to identify:
- Potential scam category.
- Key manipulation tactics.
- Warning signs and suspicious claims.
- Likely target audience.
- Recommended safety actions.

### 3. Multilingual Awareness Generation
Generate awareness content in:
- English
- Hindi
- Bengali
- Tamil
- Marathi

The generated content is designed to be understandable and accessible to different audiences.

### 4. Automated Awareness Content
Transform scam analysis into multiple content formats:

**Awareness Reels**
- Vertical 9:16 video format.
- AI-generated voiceover.
- Captions synchronized with speech timestamps.
- Short, attention-grabbing opening hook.
- EnfoldAI branding.

**Social Media Carousels**
- 5–8 concise slides.
- One key idea per slide.
- Maximum 12 words per slide.
- Final slide includes official reporting information.

**Awareness Posters**
- Social-media-ready PNG posters.
- A4 PDF format for printing.
- High-contrast, readable layouts.

### 5. Privacy and Safety
Privacy is built into the processing pipeline:
- Detects and redacts personally identifiable information (PII).
- Sanitizes phone numbers, email addresses, account identifiers, and other sensitive patterns.
- Defangs suspicious links.
- Validates generated content before packaging.
- Avoids reproducing real logos, faces, or misleading impersonation material.

### 6. Accessibility
- High-contrast visual design.
- Readable typography.
- Audience-aware language.
- Caption support for generated videos.
- Alternative text metadata for visual content.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend | Python |
| AI / LLM | Google Gemini API |
| Data Validation | Pydantic |
| Image Text Extraction | Tesseract OCR |
| Audio Processing | Edge TTS, FFmpeg |
| Speech Recognition | Whisper integration (optional) |
| Image Processing | OpenCV |
| Document Processing | PyMuPDF |
| Video Generation | FFmpeg |
| Testing | Pytest |

## System Workflow

```text
User Input
    |
    v
Content Ingestion
    |
    v
Text / Image / Audio Extraction
    |
    v
PII Detection and Sanitization
    |
    v
AI Scam Analysis
    |
    v
Multilingual Content Adaptation
    |
    v
Schema and Safety Validation
    |
    v
Content Generation
    |
    +------> Awareness Reel
    |
    +------> Social Media Carousel
    |
    +------> Awareness Poster
    |
    v
Downloadable Awareness Bundle
```

## Project Structure

```text
scam-studio/
│
├── app.py
├── requirements.txt
├── .env.example
├── README.md
│
├── studio/
│   ├── ingest.py
│   ├── extract.py
│   ├── sanitize.py
│   ├── analyze.py
│   ├── adapt.py
│   ├── guard.py
│   ├── schemas.py
│   └── reel.py
│
├── fonts/
│   ├── NotoSans_ExtraCondensed-Regular.ttf
│   ├── NotoSansDevanagari-Regular.ttf
│   ├── NotoSansBengali_Condensed-Regular.ttf
│   └── NotoSansTamil_ExtraCondensed-Regular.ttf
│
├── outputs/
│
└── tests/
```

*The exact files and optional modules may vary by project version.*

## Getting Started

### Prerequisites

- Python 3.10+
- FFmpeg and FFprobe
- Tesseract OCR
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Binal27/scam_studio.git
cd scam_studio
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not commit your `.env` file or expose API keys.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## Official Cybercrime Reporting Resources

The platform directs users towards official Indian reporting channels:

- **Cybercrime Helpline:** 1930
- **National Cyber Crime Reporting Portal:** https://cybercrime.gov.in/
- **Sanchar Saathi / Chakshu:** https://sancharsaathi.gov.in/

Users should report suspected financial cyber fraud promptly through the appropriate official channels.

## Responsible AI

EnfoldAI Scam Studio is designed as a public-interest awareness tool.

- AI-generated analysis should be treated as assistance, not a definitive legal or forensic determination.
- User-submitted content is sanitized before external AI processing.
- Generated content is validated to reduce unsafe or misleading output.
- The platform does not encourage users to interact with suspicious links or contact suspected scammers.

## Future Scope

Potential enhancements include:
- More regional Indian languages.
- Improved multilingual OCR.
- Better speech-to-text support for regional languages.
- Advanced scam-pattern detection.
- More detailed accessibility support.
- Expanded awareness templates for different audiences.
- Improved evaluation of accuracy and content safety.

## Team

**Built for EnfoldAI Scam Studio Hackathon**

**Repository:** https://github.com/Binal27/scam_studio

---

*EnfoldAI Scam Studio — Recognize the scam. Understand the signs. Share awareness.*
