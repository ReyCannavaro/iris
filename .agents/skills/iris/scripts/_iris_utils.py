"""Shared utilities for Iris built-in audio, image, and environment scripts."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import wave
from pathlib import Path


def load_env_upwards(start_path: Path | None = None) -> dict[str, str]:
    """Load key=value pairs from the nearest .env file without overriding os.environ."""
    loaded: dict[str, str] = {}
    current = (start_path or Path.cwd()).resolve()
    for directory in [current, *current.parents]:
        env_file = directory / ".env"
        if not env_file.is_file():
            continue
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
                loaded[key] = value
        break
    return loaded


def find_ffmpeg() -> str | None:
    """Locate an ffmpeg executable on PATH or via imageio-ffmpeg."""
    on_path = shutil.which("ffmpeg")
    if on_path:
        return on_path
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    return None


def get_audio_duration_seconds(audio_path: Path) -> float:
    """Measure exact duration of WAV, MP3, OGG, or M4A audio in seconds."""
    suffix = audio_path.suffix.lower()
    if suffix == ".wav":
        with wave.open(str(audio_path), "rb") as wav_file:
            frames = wav_file.getnframes()
            rate = wav_file.getframerate()
            return round(frames / float(rate), 3) if rate > 0 else 0.0

    try:
        from mutagen import File as MutagenFile  # type: ignore

        parsed = MutagenFile(str(audio_path))
        if parsed is not None and getattr(parsed, "info", None) is not None:
            length = getattr(parsed.info, "length", 0.0)
            if length:
                return round(float(length), 3)
    except Exception:
        pass

    ffmpeg_exe = find_ffmpeg()
    if ffmpeg_exe:
        proc = subprocess.run(
            [ffmpeg_exe, "-i", str(audio_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
        if match:
            hours, minutes, seconds = match.groups()
            total = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
            return round(total, 3)

    raise RuntimeError(
        f"Unable to measure duration of '{audio_path}'. Install mutagen or ffmpeg."
    )


def write_pcm16_wav(pcm_bytes: bytes, out_path: Path, sample_rate: int = 24000) -> None:
    """Wrap raw 16-bit mono PCM audio bytes into a valid WAV container."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm_bytes)


def transcode_audio(src_path: Path, dst_path: Path) -> Path:
    """Convert audio format via ffmpeg when source and target extensions differ."""
    if src_path.suffix.lower() == dst_path.suffix.lower():
        if src_path.resolve() != dst_path.resolve():
            shutil.copy2(src_path, dst_path)
        return dst_path

    ffmpeg_exe = find_ffmpeg()
    if not ffmpeg_exe:
        raise RuntimeError(
            f"Cannot convert {src_path.suffix} to {dst_path.suffix}: ffmpeg not found. "
            f"Use '{src_path.suffix}' as output extension or install imageio-ffmpeg."
        )

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [ffmpeg_exe, "-y", "-i", str(src_path), str(dst_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg transcode failed: {proc.stderr.strip()}")
    return dst_path
