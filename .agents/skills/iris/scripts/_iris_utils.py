"""Shared utilities for Iris built-in audio, caption, image, and environment scripts."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

INDONESIAN_PHONETIC_MAP = {
    "task": "tas",
    "tasks": "tas",
    "deck": "dek",
    "socmed": "sosmed",
    "deadline": "dedlain",
    "overthinking": "ofertingking",
    "feedback": "fidbek",
    "startup": "startap",
    "typo": "taipo",
    "preview": "priviu",
    "workflow": "workflou",
    "brief": "brif",
    "draft": "draf",
    "insight": "insait",
    "meeting": "miting",
    "pitching": "picing",
    "remote": "rimot",
    "script": "skrip",
    "update": "apdeit",
    "upload": "aplod",
    "download": "daunlod",
    "skill": "skil",
}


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


def normalize_indonesian_tts_text(text: str) -> str:
    """Respell common English loanwords phonetically so Indonesian TTS reads naturally."""
    # Strip inline vocal tags like <laugh> / <breath> if sent to engines that read brackets aloud
    cleaned = re.sub(r"<[^>]+>", " ", text)
    tokens = cleaned.split()
    out: list[str] = []
    for token in tokens:
        match = re.match(r"^([^\w]*)([\w-]+)([^\w]*)$", token)
        if not match:
            out.append(token)
            continue
        lead, core, trail = match.groups()
        parts = core.split("-")
        mapped_parts = [
            INDONESIAN_PHONETIC_MAP.get(p.lower(), p) for p in parts
        ]
        out.append(f"{lead}{'-'.join(mapped_parts)}{trail}")
    return " ".join(out)


def _word_weight(token: str) -> tuple[float, float]:
    """Estimate relative speech weight and trailing pause weight for a word."""
    clean = re.sub(r"[^\w]", "", token)
    speech_weight = max(1.5, float(len(clean)) + 1.2)
    pause_weight = 0.0
    if token.endswith((",", ";", ":")):
        pause_weight = 2.2
    elif token.endswith((".", "!", "?")):
        pause_weight = 4.0
    return speech_weight, pause_weight


def align_proportional_words(text: str, duration_sec: float) -> list[dict]:
    """Compute duration-weighted word timestamps across a known audio length."""
    clean_display = re.sub(r"<[^>]+>", " ", text)
    tokens = [t for t in clean_display.strip().split() if t]
    if not tokens:
        return []

    total_ms = max(200, int(round(duration_sec * 1000)))
    lead_ms = min(80, int(total_ms * 0.03))
    usable_ms = max(150, total_ms - lead_ms - min(80, int(total_ms * 0.03)))

    weights = [_word_weight(t) for t in tokens]
    total_units = sum(sw + pw for sw, pw in weights)
    ms_per_unit = usable_ms / max(total_units, 1.0)

    cursor = float(lead_ms)
    out: list[dict] = []
    for token, (sw, pw) in zip(tokens, weights):
        start_ms = int(round(cursor))
        end_ms = int(round(cursor + sw * ms_per_unit))
        end_ms = max(start_ms + 60, min(total_ms, end_ms))
        out.append({"text": token, "startMs": start_ms, "endMs": end_ms})
        cursor += (sw + pw) * ms_per_unit
    return out


def attach_original_punctuation(
    boundary_words: list[dict], original_text: str
) -> list[dict]:
    """Restore original script spelling and punctuation onto TTS WordBoundary tokens."""
    clean_display = re.sub(r"<[^>]+>", " ", original_text)
    orig_tokens = [t for t in clean_display.strip().split() if t]
    if not boundary_words or len(orig_tokens) != len(boundary_words):
        return boundary_words

    return [
        {**b_word, "text": o_tok}
        for b_word, o_tok in zip(boundary_words, orig_tokens)
    ]


def group_caption_chunks(words: list[dict], words_per_line: int = 4) -> list[dict]:
    """Group word tokens into short readable caption chunks for WordCaption."""
    step = max(1, words_per_line)
    chunks: list[dict] = []
    for i in range(0, len(words), step):
        group = words[i : i + step]
        if not group:
            continue
        chunks.append(
            {
                "text": " ".join(w["text"] for w in group),
                "startMs": group[0]["startMs"],
                "endMs": group[-1]["endMs"],
                "words": group,
            }
        )
    return chunks


def build_caption_payload(
    words: list[dict],
    duration_sec: float,
    fps: int,
    backend: str,
    words_per_line: int = 4,
    note: str | None = None,
) -> dict:
    """Build standard Remotion WordCaption JSON payload."""
    chunks = group_caption_chunks(words, words_per_line)
    payload: dict = {
        "backend": backend,
        "durationSec": duration_sec,
        "fps": fps,
        "totalFrames": int(round(duration_sec * fps)),
        "words": words,
        "chunks": chunks,
    }
    if note:
        payload["note"] = note
    return payload
