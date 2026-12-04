
from __future__ import annotations

import asyncio
import shutil
import subprocess
from pathlib import Path

from studio.schemas import AdaptedContent

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
FONT_DIR = BASE_DIR / "fonts"

VOICE_MAP = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural",
    "bn": "bn-IN-TanishaaNeural",
    "mr": "mr-IN-AarohiNeural",
}

FONT_MAP = {
    "en": ("NotoSans_ExtraCondensed-Regular.ttf", "Noto Sans"),
    "hi": ("NotoSansDevanagari-Regular.ttf", "Noto Sans Devanagari"),
    "mr": ("NotoSansDevanagari-Regular.ttf", "Noto Sans Devanagari"),
    "ta": ("NotoSansTamil_ExtraCondensed-Regular.ttf", "Noto Sans Tamil"),
    "bn": ("NotoSansBengali_Condensed-Regular.ttf", "Noto Sans Bengali"),
}


def ass_time(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, rem = divmod(centiseconds, 360000)
    minutes, rem = divmod(rem, 6000)
    secs, cs = divmod(rem, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{cs:02}"


def make_ass(content: AdaptedContent, duration: float, font: str) -> str:
    captions = [
        str(c).strip()
        for c in content.captions
        if str(c).strip()
    ]
    if not captions:
        captions = ["Pause. Check. Verify."]

    weights = [max(len(c), 1) for c in captions]
    total_weight = sum(weights)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font},58,&H00FFFFFF,&H000000FF,&H80000000,&H64000000,1,0,0,0,100,100,0,0,1,3,0,8,80,80,180,1
Style: Caption,{font},48,&H00FFFFFF,&H000000FF,&H80000000,&H64000000,0,0,0,0,100,100,0,0,1,3,0,2,100,100,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    events = []

    title = (
        "EnfoldAI Scam Studio\\N"
        + content.reel_hook.strip()
    )
    events.append(
        f"Dialogue: 0,{ass_time(0)},{ass_time(duration)},"
        f"Title,,0,0,0,,{title}"
    )

    current = 0.0
    for caption, weight in zip(captions, weights):
        slot = duration * weight / total_weight
        end = min(current + slot, duration)
        safe_caption = caption.replace("\n", r"\N")
        events.append(
            f"Dialogue: 1,{ass_time(current)},{ass_time(end)},"
            f"Caption,,0,0,0,,{safe_caption}"
        )
        current = end

    return header + "\n".join(events) + "\n"


def _filter_path(path: Path) -> str:
    value = path.resolve().as_posix()
    return value.replace(":", r"\:").replace("'", r"\'")


def create_reel(
    content: AdaptedContent,
    output_dir: str | Path | None = None,
) -> dict:
    out = Path(output_dir or OUTPUT_DIR)
    out.mkdir(parents=True, exist_ok=True)

    audio_path = out / "voiceover.mp3"
    srt_path = out / "captions.srt"
    ass_path = out / "reel_subtitles.ass"
    video_path = out / "reel.mp4"

    language = content.language
    if language not in VOICE_MAP:
        raise ValueError(f"Unsupported language: {language}")

    font_filename, font_family = FONT_MAP[language]
    font_path = FONT_DIR / font_filename
    if not font_path.exists():
        raise FileNotFoundError(f"Font not found: {font_path}")

    try:
        import edge_tts

        async def synthesize():
            communicator = edge_tts.Communicate(
                content.voiceover,
                VOICE_MAP[language],
            )
            await communicator.save(str(audio_path))

        asyncio.run(synthesize())

    except Exception as exc:
        raise RuntimeError(f"Voiceover generation failed: {exc}") from exc

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("FFmpeg and FFprobe must be installed.")

    probe = subprocess.run(
        [
            ffprobe, "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    duration = float(probe.stdout.strip())
    if duration < 15 or duration > 45:
        raise RuntimeError(
            f"Voiceover duration is {duration:.1f}s. "
            "The reel must be between 15 and 45 seconds."
        )

    ass_path.write_text(
        make_ass(content, duration, font_family),
        encoding="utf-8-sig",
    )

    # Keep a separate SRT download for accessibility.
    srt_path.write_text(
        "\n".join(
            f"{i}\n{ass_time(duration * i / len(content.captions))} --> "
            f"{ass_time(duration * (i + 1) / len(content.captions))}\n{text}\n"
            for i, text in enumerate(content.captions, 1)
        ),
        encoding="utf-8",
    )

    subtitle_file = _filter_path(ass_path)
    fonts_directory = _filter_path(FONT_DIR)

    video_filter = (
        f"subtitles=filename='{subtitle_file}':"
        f"fontsdir='{fonts_directory}'"
    )

    command = [
        ffmpeg, "-y",
        "-f", "lavfi",
        "-i", f"color=c=0x14212b:s=1080x1920:r=24:d={duration}",
        "-i", str(audio_path),
        "-vf", video_filter,
        "-t", str(duration),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "28",
        "-c:a", "aac",
        "-b:a", "96k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(video_path),
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            "Video rendering failed:\n"
            + (exc.stderr[-3000:] if exc.stderr else str(exc))
        ) from exc

    return {
        "video": str(video_path),
        "audio": str(audio_path),
        "srt": str(srt_path),
    }
