"""Voice mastering tool for user-recorded mic/phone narration in Iris."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import find_ffmpeg, get_audio_duration_seconds


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean and master user-recorded voiceover audio with FFmpeg."
    )
    parser.add_argument("--in", dest="src", required=True, help="Raw input audio file (.wav, .mp3, .m4a).")
    parser.add_argument("--out", required=True, help="Mastered output path (.mp3 or .wav).")
    parser.add_argument(
        "--trim-silence",
        action="store_true",
        default=True,
        help="Trim dead silence at start and overly long pauses.",
    )
    parser.add_argument(
        "--no-trim-silence",
        dest="trim_silence",
        action="store_false",
        help="Disable silence trimming.",
    )
    parser.add_argument("--fps", type=int, default=30, help="Target FPS for frame count report.")
    args = parser.parse_args()

    ffmpeg_exe = find_ffmpeg()
    if not ffmpeg_exe:
        raise RuntimeError("FFmpeg not found (install imageio-ffmpeg or global ffmpeg).")

    src_path = Path(args.src)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    filters = [
        "highpass=f=85",
        "lowpass=f=12500",
        "acompressor=threshold=-20dB:ratio=3:attack=10:release=120",
        "loudnorm=I=-14:TP=-1.5:LRA=11",
    ]
    if args.trim_silence:
        filters.insert(
            0,
            "silenceremove=start_periods=1:start_duration=0.08:start_threshold=-42dB:stop_periods=-1:stop_duration=0.45:stop_threshold=-42dB",
        )

    proc = subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(src_path),
            "-af",
            ",".join(filters),
            str(out_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg mastering failed: {proc.stderr.strip()}")

    duration = get_audio_duration_seconds(out_path)
    print(
        json.dumps(
            {
                "input": str(src_path),
                "output": str(out_path),
                "trimSilence": args.trim_silence,
                "duration_sec": duration,
                "frames_30fps": int(round(duration * args.fps)),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
