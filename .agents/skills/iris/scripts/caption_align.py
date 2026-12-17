"""Hybrid word-level caption timestamp aligner for Iris Remotion videos."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import get_audio_duration_seconds


def _align_with_whisper(audio_path: Path, lang: str | None) -> list[dict]:
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(audio_path),
        language=lang,
        word_timestamps=True,
        vad_filter=True,
    )
    words: list[dict] = []
    for seg in segments:
        for w in getattr(seg, "words", []) or []:
            token = w.word.strip()
            if not token:
                continue
            words.append(
                {
                    "text": token,
                    "startMs": int(round(w.start * 1000)),
                    "endMs": int(round(w.end * 1000)),
                }
            )
    return words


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


def _align_proportional(text: str, duration_sec: float) -> list[dict]:
    tokens = [t for t in text.strip().split() if t]
    if not tokens:
        return []

    # Leave small natural breath padding at start/end so captions never flash at frame 0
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


def _group_chunks(words: list[dict], words_per_line: int) -> list[dict]:
    chunks: list[dict] = []
    for i in range(0, len(words), words_per_line):
        group = words[i : i + words_per_line]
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate word-level caption JSON for Remotion.")
    parser.add_argument("--audio", required=True, help="Path to scene voiceover audio.")
    parser.add_argument("--text", default="", help="Spoken script text (required for fallback mode).")
    parser.add_argument("--out", required=True, help="Output JSON file path.")
    parser.add_argument("--backend", default="auto", choices=["auto", "whisper", "proportional"])
    parser.add_argument("--lang", default="id", help="Language code for Whisper (e.g., id, en).")
    parser.add_argument("--words-per-line", type=int, default=4, help="Words per caption line.")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS for frame metadata.")
    args = parser.parse_args()

    audio_path = Path(args.audio)
    duration_sec = get_audio_duration_seconds(audio_path)

    used_backend = args.backend
    words: list[dict] = []
    note: str | None = None

    if args.backend in ("auto", "whisper"):
        try:
            words = _align_with_whisper(audio_path, args.lang)
            used_backend = "whisper"
        except Exception as exc:
            if args.backend == "whisper":
                raise
            note = f"faster-whisper unavailable ({exc}); used duration-weighted alignment."

    if not words:
        if not args.text.strip():
            raise RuntimeError(
                "No Whisper alignment available and --text was empty. Pass --text for fallback alignment."
            )
        words = _align_proportional(args.text, duration_sec)
        used_backend = "proportional"

    chunks = _group_chunks(words, max(1, args.words_per_line))
    payload = {
        "backend": used_backend,
        "durationSec": duration_sec,
        "fps": args.fps,
        "totalFrames": int(round(duration_sec * args.fps)),
        "words": words,
        "chunks": chunks,
    }
    if note:
        payload["note"] = note

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "backend": used_backend,
                "output": str(out_path),
                "wordCount": len(words),
                "chunkCount": len(chunks),
                "durationSec": duration_sec,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
