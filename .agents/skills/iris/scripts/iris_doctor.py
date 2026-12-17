"""Diagnostic tool for Iris runtime dependencies, local tools, and optional API keys."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import find_ffmpeg, load_env_upwards


def _command_version(cmd: str, flag: str = "--version") -> str | None:
    exe = shutil.which(cmd)
    if not exe:
        return None
    proc = subprocess.run([exe, flag], capture_output=True, text=True, check=False)
    output = (proc.stdout or proc.stderr or "").strip().splitlines()
    return output[0] if output else exe


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> None:
    load_env_upwards()
    ffmpeg_path = find_ffmpeg()
    report = {
        "os": platform.system(),
        "python": platform.python_version(),
        "node": _command_version("node", "-v"),
        "npm": _command_version("npm", "-v"),
        "ffmpeg": ffmpeg_path,
        "local_modules": {
            "pillow": _has_module("PIL"),
            "rembg": _has_module("rembg"),
            "edge_tts": _has_module("edge_tts"),
            "faster_whisper": _has_module("faster_whisper"),
            "mutagen": _has_module("mutagen"),
            "vtracer": _has_module("vtracer"),
            "numpy": _has_module("numpy"),
        },
        "windows_sapi_available": platform.system() == "Windows",
        "optional_api_keys_configured": {
            "GEMINI_API_KEY": bool(os.environ.get("GEMINI_API_KEY")),
            "OPENAI_API_KEY": bool(os.environ.get("OPENAI_API_KEY")),
            "ELEVENLABS_API_KEY": bool(os.environ.get("ELEVENLABS_API_KEY")),
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
