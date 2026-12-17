"""Zero-dependency procedural WAV synthesizer for Iris motion and UI sound effects."""

from __future__ import annotations

import argparse
import json
import math
import random
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44100


def _clamp_sample(val: float) -> int:
    clipped = max(-0.98, min(0.98, val))
    return int(clipped * 32767)


def _synth_pop(duration: float = 0.14) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    out: list[float] = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 320.0 + 480.0 * math.exp(-t * 36.0)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(min(1.0, t / 0.008) * math.pi * 0.5) * math.exp(-t * 28.0)
        out.append(0.75 * env * math.sin(phase))
    return out


def _synth_whoosh(duration: float = 0.36) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    rng = random.Random(42)
    out: list[float] = []
    low = 0.0
    for i in range(n):
        t = i / max(1, n - 1)
        # Bell-shaped volume envelope with exponential tail
        env = (math.sin(t * math.pi) ** 1.6) * 0.65
        white = rng.uniform(-1.0, 1.0)
        cutoff = 0.04 + 0.25 * math.sin(t * math.pi)
        low += cutoff * (white - low)
        out.append(env * low * 2.2)
    return out


def _synth_chime(duration: float = 0.55) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    freqs = [587.33, 880.0, 1174.66]  # D5, A5, D6 bright triad
    out: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        attack = min(1.0, t / 0.01)
        val = 0.0
        for idx, f in enumerate(freqs):
            delay = idx * 0.035
            if t >= delay:
                local_t = t - delay
                env = attack * math.exp(-local_t * 6.5)
                val += env * math.sin(2.0 * math.pi * f * local_t) * 0.28
        out.append(val)
    return out


def _synth_click(duration: float = 0.06) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    out: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 95.0)
        tone = math.sin(2.0 * math.pi * 1450.0 * t) + 0.5 * math.sin(2.0 * math.pi * 2900.0 * t)
        out.append(0.45 * env * tone)
    return out


def _synth_error(duration: float = 0.34) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    out: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # Two short descending buzz pulses
        freq = 220.0 if t < 0.14 else 165.0
        local_t = t if t < 0.14 else t - 0.16
        if local_t < 0:
            out.append(0.0)
            continue
        env = min(1.0, local_t / 0.008) * math.exp(-local_t * 14.0)
        wave_val = math.sin(2.0 * math.pi * freq * local_t) + 0.35 * math.sin(
            2.0 * math.pi * freq * 2.0 * local_t
        )
        out.append(0.45 * env * wave_val)
    return out


def _synth_riser(duration: float = 0.65) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    rng = random.Random(7)
    out: list[float] = []
    phase = 0.0
    low = 0.0
    for i in range(n):
        p = i / max(1, n - 1)
        freq = 140.0 * (4.2 ** p)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        low += (0.03 + 0.22 * p) * (rng.uniform(-1.0, 1.0) - low)
        env = (p ** 1.7) * (1.0 - max(0.0, (p - 0.9) / 0.1))
        out.append(env * (0.45 * math.sin(phase) + 0.45 * low))
    return out


PRESETS = {
    "pop": _synth_pop,
    "whoosh": _synth_whoosh,
    "chime": _synth_chime,
    "click": _synth_click,
    "error": _synth_error,
    "riser": _synth_riser,
}


def write_wav(samples: list[float], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    packed = b"".join(struct.pack("<h", _clamp_sample(s)) for s in samples)
    with wave.open(str(out_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(packed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize local WAV sound effects for Iris.")
    parser.add_argument("--preset", required=True, choices=sorted(PRESETS.keys()))
    parser.add_argument("--out", required=True, help="Output .wav file path")
    args = parser.parse_args()

    out_path = Path(args.out)
    samples = PRESETS[args.preset]()
    write_wav(samples, out_path)
    duration = round(len(samples) / SAMPLE_RATE, 3)
    print(json.dumps({"preset": args.preset, "output": str(out_path), "duration_sec": duration}))


if __name__ == "__main__":
    main()
