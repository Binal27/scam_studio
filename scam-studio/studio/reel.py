from __future__ import annotations
import asyncio
import os
import shutil
import subprocess
from pathlib import Path
from studio.schemas import AdaptedContent

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"


def _srt_time(seconds: float) -> str:
    ms = int(seconds * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def make_srt(captions: list[str], duration: float) -> str:
    if not captions:
        captions = ["EnfoldAI Scam Studio: Pause. Check. Verify."]
    slot = max(duration / len(captions), 1.0)
    chunks = []
    for i, caption in enumerate(captions, 1):
        start = (i - 1) * slot
        end = min(i * slot, duration)
        chunks.append(f"{i}\n{_srt_time(start)} --> {_srt_time(end)}\n{caption}\n")
    return "\n".join(chunks)


def create_reel(content: AdaptedContent, output_dir: str | Path | None = None) -> dict:
    out = Path(output_dir or OUTPUT_DIR)
    out.mkdir(parents=True, exist_ok=True)
    audio_path = out / "voiceover.mp3"
    srt_path = out / "captions.srt"
    video_path = out / "reel.mp4"

    try:
        import edge_tts
        voice_map = {"en": "en-IN-NeerjaNeural", "hi": "hi-IN-SwaraNeural",
                     "ta": "ta-IN-PallaviNeural", "bn": "bn-IN-TanishaaNeural",
                     "mr": "mr-IN-AarohiNeural"}
        async def synth():
            communicate = edge_tts.Communicate(
                content.voiceover, voice_map.get(content.language, voice_map["en"])
            )
            await communicate.save(str(audio_path))
        asyncio.run(synth())
    except Exception as exc:
        raise RuntimeError(
            "TTS failed. Install edge-tts and check network access. "
            "No voiceover was fabricated."
        ) from exc

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed or not available on PATH.")
    # Simple typographic background video; subtitles are burned in.
    title_file = out / "reel_title.txt"
    title_file.write_text("EnfoldAI Scam Studio\\n" + content.reel_hook, encoding="utf-8")
    srt_path.write_text(make_srt(content.captions, 30), encoding="utf-8")
    cmd = [
        ffmpeg, "-y", "-f", "lavfi", "-i", "color=c=0x14212b:s=1080x1920:d=30:r=24",
        "-i", str(audio_path), "-vf",
        f"drawtext=textfile='{title_file.as_posix()}':fontcolor=white:fontsize=58:"
        "x=(w-text_w)/2:y=300:box=1:boxcolor=black@0.35:boxborderw=30,"
        f"subtitles='{srt_path.as_posix()}'",
        "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
        "-c:a", "aac", "-b:a", "64k", "-pix_fmt", "yuv420p", str(video_path)
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return {"video": str(video_path), "audio": str(audio_path), "srt": str(srt_path)}
