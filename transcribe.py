#!/usr/bin/env python3
"""Download a TikTok (or any yt-dlp-supported) video and transcribe its audio."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def download_audio(url: str, out_dir: Path) -> Path:
    out_template = str(out_dir / "audio.%(ext)s")
    cmd = [
        "yt-dlp",
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", out_template,
        "--no-playlist",
        "--quiet",
        "--no-warnings",
        url,
    ]
    subprocess.run(cmd, check=True)
    audio_files = list(out_dir.glob("audio.*"))
    if not audio_files:
        raise RuntimeError("yt-dlp finished but no audio file was produced")
    return audio_files[0]


def transcribe(audio_path: Path, model_size: str, language: str | None) -> tuple[str, list[dict], str]:
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(audio_path),
        language=language,
        vad_filter=True,
    )
    collected = []
    parts = []
    for seg in segments:
        collected.append({"start": seg.start, "end": seg.end, "text": seg.text})
        parts.append(seg.text.strip())
    detected = info.language
    full_text = " ".join(parts).strip()
    return full_text, collected, detected


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Video URL (TikTok, YouTube, etc.)")
    parser.add_argument(
        "--model",
        default="small",
        help="faster-whisper model size: tiny, base, small, medium, large-v3 (default: small)",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Force language code (e.g. 'ru', 'en'). Default: auto-detect.",
    )
    parser.add_argument(
        "--timestamps",
        action="store_true",
        help="Print per-segment timestamps instead of plain text.",
    )
    parser.add_argument(
        "--keep-audio",
        metavar="PATH",
        help="Save the extracted audio file to this path.",
    )
    args = parser.parse_args()

    if shutil.which("yt-dlp") is None:
        print("error: yt-dlp not found in PATH", file=sys.stderr)
        return 1
    if shutil.which("ffmpeg") is None:
        print("error: ffmpeg not found in PATH", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        print(f"[1/2] downloading audio from {args.url}", file=sys.stderr)
        audio_path = download_audio(args.url, tmp_dir)

        if args.keep_audio:
            shutil.copy(audio_path, args.keep_audio)

        print(f"[2/2] transcribing with whisper '{args.model}'", file=sys.stderr)
        text, segments, detected = transcribe(audio_path, args.model, args.language)

    print(f"# language: {detected}", file=sys.stderr)
    if args.timestamps:
        for seg in segments:
            print(f"[{seg['start']:7.2f} -> {seg['end']:7.2f}] {seg['text'].strip()}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
