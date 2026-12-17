"""Zero-dependency procedural background music (BGM) loop synthesizer for Iris."""

from __future__ import annotations

import argparse
import json
import math
import random
import struct
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import transcode_audio

SAMPLE_RATE = 44100

MOOD_CONFIGS = {
    "upbeat-marimba": {
        "bpm": 116,
        "chords": [
            [261.63, 329.63, 392.00],  # C
            [220.00, 261.63, 329.63],  # Am
            [174.61, 220.00, 261.63],  # F
            [196.00, 246.94, 293.66],  # G
        ],
        "bass_div": 2,
        "bright": 0.45,
        "perc": 0.08,
    },
    "chill-lofi": {
        "bpm": 86,
        "chords": [
            [261.63, 329.63, 392.00, 493.88],  # Cmaj7
            [220.00, 261.63, 329.63, 392.00],  # Am7
            [174.61, 220.00, 261.63, 329.63],  # Fmaj7
            [196.00, 246.94, 293.66, 349.23],  # G7
        ],
        "bass_div": 1,
        "bright": 0.18,
        "perc": 0.04,
    },
    "warm-inspiring": {
        "bpm": 100,
        "chords": [
            [293.66, 369.99, 440.00],  # D
            [220.00, 277.18, 329.63],  # A
            [246.94, 293.66, 369.99],  # Bm
            [196.00, 246.94, 293.66],  # G
        ],
        "bass_div": 2,
        "bright": 0.3,
        "perc": 0.05,
    },
    "tense-pulse": {
        "bpm": 122,
        "chords": [
            [220.00, 261.63, 329.63],  # Am
            [174.61, 220.00, 261.63],  # F
            [196.00, 246.94, 293.66],  # G
            [164.81, 196.00, 246.94],  # Em
        ],
        "bass_div": 4,
        "bright": 0.35,
        "perc": 0.1,
    },
}


def _render_bgm(preset: str, bars: int) -> tuple[list[float], float]:
    cfg = MOOD_CONFIGS[preset]
    bpm = cfg["bpm"]
    chords = cfg["chords"]
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0
    total_sec = bars * bar_sec
    total_samples = int(round(total_sec * SAMPLE_RATE))

    rng = random.Random(101)
    samples = [0.0] * total_samples
    step_sec = beat_sec / 2.0  # 8th-note arpeggio / pulse grid
    total_steps = int(round(total_sec / step_sec))

    for step in range(total_steps):
        bar_idx = (step // 8) % len(chords)
        chord = chords[bar_idx]
        note_freq = chord[step % len(chord)]
        if step % 4 == 0:
            note_freq *= 2.0 if cfg["bright"] > 0.3 else 1.0

        start_idx = int(step * step_sec * SAMPLE_RATE)
        note_len = int(min(0.45, step_sec * 1.4) * SAMPLE_RATE)
        for i in range(note_len):
            idx = start_idx + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            env = min(1.0, t / 0.012) * math.exp(-t * (6.5 if cfg["bright"] > 0.3 else 4.2))
            tone = math.sin(2.0 * math.pi * note_freq * t) + (
                cfg["bright"] * 0.35 * math.sin(4.0 * math.pi * note_freq * t)
            )
            samples[idx] += 0.16 * env * tone

        # Soft sub bass pulse
        if step % max(1, 8 // cfg["bass_div"]) == 0:
            bass_freq = chord[0] * 0.5
            bass_len = int(min(0.7, step_sec * 2.0) * SAMPLE_RATE)
            for i in range(bass_len):
                idx = start_idx + i
                if idx >= total_samples:
                    break
                t = i / SAMPLE_RATE
                env = min(1.0, t / 0.018) * math.exp(-t * 3.8)
                samples[idx] += 0.22 * env * math.sin(2.0 * math.pi * bass_freq * t)

        # Light shaker/hi-hat tick on off-beats
        if step % 2 == 1 and cfg["perc"] > 0:
            hat_len = int(0.045 * SAMPLE_RATE)
            for i in range(hat_len):
                idx = start_idx + i
                if idx >= total_samples:
                    break
                t = i / SAMPLE_RATE
                env = math.exp(-t * 75.0)
                samples[idx] += cfg["perc"] * env * rng.uniform(-1.0, 1.0)

    # Smooth micro-fade at loop edges to avoid clicks on loop restart
    fade_n = int(0.03 * SAMPLE_RATE)
    for i in range(min(fade_n, total_samples // 2)):
        w = i / float(fade_n)
        samples[i] *= w
        samples[total_samples - 1 - i] *= w

    return samples, round(total_sec, 3)


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize loopable background music for Iris.")
    parser.add_argument(
        "--preset",
        default="upbeat-marimba",
        choices=sorted(MOOD_CONFIGS.keys()),
    )
    parser.add_argument("--bars", type=int, default=4, help="Number of 4/4 bars per loop.")
    parser.add_argument("--out", required=True, help="Output .mp3 or .wav path.")
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    samples, duration_sec = _render_bgm(args.preset, max(1, args.bars))
    packed = b"".join(struct.pack("<h", int(max(-0.95, min(0.95, s)) * 32767)) for s in samples)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_wav = Path(tmp_dir) / "bgm.wav"
        with wave.open(str(tmp_wav), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(SAMPLE_RATE)
            wav_file.writeframes(packed)
        transcode_audio(tmp_wav, out_path)

    print(
        json.dumps(
            {
                "preset": args.preset,
                "bars": args.bars,
                "output": str(out_path),
                "duration_sec": duration_sec,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
