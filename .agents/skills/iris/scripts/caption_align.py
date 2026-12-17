"""Hybrid word-level caption timestamp aligner for Iris Remotion videos."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import (
    align_proportional_words,
    build_caption_payload,
    get_audio_duration_seconds,
)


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
        words = align_proportional_words(args.text, duration_sec)
        used_backend = "proportional"

    payload = build_caption_payload(
        words=words,
        duration_sec=duration_sec,
        fps=args.fps,
        backend=used_backend,
        words_per_line=args.words_per_line,
        note=note,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "backend": used_backend,
                "output": str(out_path),
                "wordCount": len(words),
                "chunkCount": len(payload["chunks"]),
                "durationSec": duration_sec,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
